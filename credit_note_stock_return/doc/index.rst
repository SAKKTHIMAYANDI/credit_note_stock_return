Credit Note Stock Return
========================

Overview
--------

The module creates a stock return transfer when a customer credit note is posted.
It identifies completed customer deliveries through the credit note lines'
linked Sales Order lines.

Configuration
-------------

No additional configuration is required after installation. The **Return Goods
to Stock** checkbox is available on customer credit notes while they are in
draft. It is enabled by default.

Workflow
--------

#. Deliver products from a Sales Order and validate the delivery.
#. Create and post the customer invoice.
#. Create a credit note from that invoice.
#. Confirm that the credited quantities correspond to goods physically being
   returned.
#. Leave **Return Goods to Stock** enabled and post the credit note.
#. Open the **Stock Return** smart button to inspect the generated transfer.

Operational warning
-------------------

The module automatically validates generated return transfers. It does not
wait for a warehouse operator to physically receive or inspect the goods.
Disable the option for price-only credits or where a manual return has already
been processed. Validate warehouse routes, lot/serial tracking, valuation,
accounting and multi-company behavior in a staging database.

Compatibility
-------------

This package targets Odoo 20.0. Use the earlier 18.0 / 19.0 releases of the module for those versions.

Support
-------

USA Software Technologies
https://usa-software-technologies.odoo.com/
usasoftwaretechnologies@gmail.com
sakkthimayandi@gmail.com
