{
    "name": "Credit Note Stock Return",
    "version": "19.0.1.0.0",
    "category": "Inventory/Inventory",
    "summary": "Automatically return credited products to warehouse stock",
    "description": """
Credit Note Auto Stock Return
=============================

Automatically creates and validates stock return transfers when a customer
credit note is posted. The return is linked to the original sales delivery
when matching sales order lines are available.

Features:
- Optional Return Goods to Stock control on customer credit notes.
- Creates stock return transfers from completed deliveries linked to sales.
- Supports partial quantities and prevents returning quantities already
  returned against the original delivery.
- Provides a Stock Return smart button on the credit note.
- Includes automated tests for one-step and three-step warehouse flows.

Important:
This module is designed for customer credit notes linked to sales deliveries.
Review the README and test the workflow in a staging database before using
it in production. It does not physically verify that goods have been received.
""",
    "author": "USA Software Technologies",
    "website": "https://usa-software-technologies.odoo.com/",
    "support": "usasoftwaretechnologies@gmail.com",
    "license": "LGPL-3",
    "depends": [
        "sale_stock",
    ],
    "data": [
        "views/account_move_views.xml",
    ],
    "images": [
        "static/description/banner.png",
    ],
    "installable": True,
    "application": False,
}
