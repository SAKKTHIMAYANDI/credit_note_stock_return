from odoo import _, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    auto_stock_return = fields.Boolean(
        string="Return Goods to Stock", default=True, copy=False,
        help="Untick for price-only credit notes, or if the goods were already returned manually.")
    return_picking_ids = fields.One2many(
        "stock.picking", "credit_note_id", string="Stock Returns", copy=False)

    def _post(self, soft=True):
        posted = super()._post(soft)
        for move in posted.filtered(
                lambda m: m.move_type == "out_refund" and m.auto_stock_return):
            # sudo: the accountant may not have Inventory access rights
            move.sudo().with_company(move.company_id)._return_credited_goods()
        return posted

    def _return_credited_goods(self):
        self.ensure_one()
        if self.return_picking_ids:  # reset to draft and posted again
            return
        to_return = {}  # {delivery picking: {delivery move: quantity}}
        planned = {}  # {delivery move id: quantity already taken by this credit note}
        problems = []
        lines = self.invoice_line_ids.filtered(
            lambda l: l.product_id.is_storable and l.quantity > 0)
        for line in lines:
            product = line.product_id
            uom = product.uom_id
            remaining = line.product_uom_id._compute_quantity(line.quantity, product.uom_id)
            deliveries = line.sale_line_ids.move_ids.filtered(
                lambda m: m.state == "done" and m.product_id == product
                and m.location_dest_id.usage == "customer"
            ).sorted("id", reverse=True)
            for delivery in deliveries:
                # convert everything to the product's unit of measure
                delivered = delivery.uom_id._compute_quantity(delivery.quantity, product.uom_id)
                returned = sum(
                    m.uom_id._compute_quantity(m.quantity, product.uom_id)
                    if m.state == "done" else m.product_qty
                    for m in delivery.returned_move_ids if m.state != "cancel")
                available = delivered - returned - planned.get(delivery.id, 0)
                qty = min(available, remaining)
                if uom.compare(qty, 0) <= 0:
                    continue
                quantities = to_return.setdefault(delivery.picking_id, {})
                quantities[delivery] = quantities.get(delivery, 0) + qty
                planned[delivery.id] = planned.get(delivery.id, 0) + qty
                remaining -= qty
            if uom.compare(remaining, 0) > 0:
                problems.append(_(
                    "%(product)s: %(qty)s not returned (no matching delivery from a sales order).",
                    product=product.display_name, qty=remaining))

        for picking, quantities in to_return.items():
            self._create_validated_return(picking, quantities)
        for problem in problems:
            self.message_post(body=problem)

    def _create_validated_return(self, picking, quantities):
        # Odoo 20: the return wizard is gone; a return is a draft picking created
        # from the delivery, holding one move per delivery move.
        new_picking = picking._create_return()
        new_picking.credit_note_id = self

        # Put goods in the main stock location (also for 2/3-step delivery)
        stock_location = picking.picking_type_id.warehouse_id.lot_stock_id
        if stock_location:
            new_picking.location_dest_id = stock_location

        for move in new_picking.move_ids:
            move.product_uom_qty = quantities.get(move.origin_returned_move_id, 0)
        # only keep the moves of the credited products
        new_picking.move_ids.filtered(
            lambda m: m.uom_id.is_zero(m.product_uom_qty)).unlink()
        if stock_location:
            new_picking.move_ids.location_dest_id = stock_location
        if "to_refund" in new_picking.move_ids._fields:
            # decrease delivered quantity on the sales order
            new_picking.move_ids.to_refund = True

        new_picking.action_confirm()
        new_picking.action_assign()
        if stock_location:
            new_picking.move_line_ids.location_dest_id = stock_location

        for move in new_picking.move_ids:
            move.quantity = move.product_uom_qty
            move.picked = True
        new_picking.with_context(skip_backorder=True, skip_sms=True).button_validate()
        self.message_post(body=_("Goods returned to stock: %s", new_picking.name))

    def action_view_stock_returns(self):
        self.ensure_one()
        action = {
            "type": "ir.actions.act_window",
            "name": _("Stock Returns"),
            "res_model": "stock.picking",
            "view_mode": "list,form",
            "domain": [("credit_note_id", "=", self.id)],
        }
        if len(self.return_picking_ids) == 1:
            action.update(view_mode="form", res_id=self.return_picking_ids.id)
        return action


class StockPicking(models.Model):
    _inherit = "stock.picking"

    credit_note_id = fields.Many2one("account.move", readonly=True, copy=False, index=True)