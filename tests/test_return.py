from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestCreditNoteReturn(TransactionCase):

    def _run(self, steps):
        wh = self.env["stock.warehouse"].search([("company_id", "=", self.env.company.id)], limit=1)
        wh.delivery_steps = steps
        tyre = self.env["product.product"].create(
            {"name": "Tyre", "is_storable": True, "invoice_policy": "delivery"})
        self.env["stock.quant"]._update_available_quantity(tyre, wh.lot_stock_id, 50)
        partner = self.env["res.partner"].create({"name": "Customer"})
        order = self.env["sale.order"].create({
            "partner_id": partner.id,
            "order_line": [Command.create({"product_id": tyre.id, "product_uom_qty": 20})],
        })
        order.action_confirm()
        for _i in range(3):
            for picking in order.picking_ids.filtered(lambda p: p.state not in ("done", "cancel")):
                picking.action_assign()
                for move in picking.move_ids:
                    move.quantity = move.product_uom_qty
                    move.picked = True
                picking.button_validate()
        self.assertEqual(order.order_line.qty_delivered, 20)
        self.assertEqual(tyre.free_qty, 30)
        invoice = order._create_invoices()
        invoice.action_post()
        wizard = self.env["account.move.reversal"].with_context(
            active_model="account.move", active_ids=invoice.ids
        ).create({"journal_id": invoice.journal_id.id})
        credit = self.env["account.move"].browse(wizard.refund_moves()["res_id"])
        credit.invoice_line_ids.quantity = 5
        credit.action_post()
        self.assertEqual(credit.return_picking_ids.state, "done")
        self.assertEqual(credit.return_picking_ids.location_dest_id, wh.lot_stock_id)
        tyre.invalidate_recordset()
        self.assertEqual(tyre.free_qty, 35)
        self.assertEqual(order.order_line.qty_delivered, 15)
        # reset and repost must not return twice
        credit.button_draft()
        credit.action_post()
        self.assertEqual(len(credit.return_picking_ids), 1)

    def test_one_step(self):
        self._run("ship_only")

    def test_three_step(self):
        self._run("pick_pack_ship")
