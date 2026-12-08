# Credit Note Stock Return

**Publisher:** USA Software Technologies  
**Website:** https://usa-software-technologies.odoo.com/  
**Support:** usasoftwaretechnologies@gmail.com  
**Developer contact:** sakkthimayandi@gmail.com  
**Target version:** Odoo 18.0  
**License:** LGPL-3

## Overview

Credit Note Stock Return automates the creation of an inventory return transfer
when a customer credit note is posted. It uses the credit note's linked sales
order lines to find completed customer deliveries and returns the credited
quantities against those deliveries.

## Features

- Adds a **Return Goods to Stock** option to customer credit notes.
- Creates return transfers for matching completed deliveries.
- Handles partial credit-note quantities.
- Accounts for quantities already returned against the original delivery.
- Links generated return transfers to the credit note.
- Adds a **Stock Return** smart button to open related return transfers.
- Includes automated tests for one-step and three-step warehouse delivery.

## Requirements

- Odoo 18.0
- `sale_stock` (which brings the required Sales, Inventory and Accounting dependencies)

## Installation

1. Back up your database.
2. Copy the `credit_note_stock_return` directory into a directory listed in
   your Odoo `addons_path`.
3. Restart the Odoo service.
4. Update the Apps list.
5. Search for **Credit Note Stock Return**.
6. Install the module.
7. Test the complete workflow in a staging database before production use.

Command-line installation example:

```bash
./odoo-bin -d YOUR_DATABASE -i credit_note_stock_return --stop-after-init
```

## How to use

1. Create and validate a delivery for a product on a Sales Order.
2. Create a customer invoice from that Sales Order and post it.
3. Create a credit note (refund) from the original invoice.
4. Set the credited product quantities.
5. Keep **Return Goods to Stock** enabled if the goods are physically being
   returned and should go back into inventory.
6. Post the credit note.
7. Open the **Stock Return** smart button to review the generated transfer.
8. Verify the destination location and available stock quantity.

Untick **Return Goods to Stock** for price-only credit notes or when the goods
have already been returned manually. Do not create a second manual return for
the same goods.

## Important behavior and limitations

- The automatic return depends on credit-note lines retaining their links to
  the original Sales Order lines (`sale_line_ids`).
- Credit-note lines without a matching completed customer delivery cannot be
  automatically returned. The module posts a message on the credit note for
  the unmatched quantity.
- This module does not confirm that goods have physically arrived or passed
  quality inspection. It automatically validates the generated return transfer.
- Test products tracked by lots or serial numbers, multi-company setups,
  multiple warehouses, return routes and valuation/accounting behavior in your
  own configuration before production use.
- Test any localization or customizations that alter the standard return
  picking workflow.
- The module is supplied for Odoo 18.0. Odoo 19.0 compatibility has not been
  established by this package.

## Testing

The included tests cover one-step (`ship_only`) and three-step
(`pick_pack_ship`) delivery configurations. Run them on an Odoo 18 test
database with the module's dependencies installed:

```bash
./odoo-bin -d YOUR_TEST_DATABASE -u credit_note_stock_return \
    --test-enable --stop-after-init
```

A successful package build is not a substitute for running these tests against
the exact Odoo build and configuration used by your deployment.

## Support

- usasoftwaretechnologies@gmail.com
- sakkthimayandi@gmail.com
- https://usa-software-technologies.odoo.com/
