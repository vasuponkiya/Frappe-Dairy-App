import frappe
from frappe.model.mapper import get_mapped_doc
from dairy_app.dairy_management_app.utils.milk_utils import get_item_variant

def build_pr_item(mc_doc):
    """
    Returns a dict for PR item row from a Milk Collection doc.
    Pre-fills item_name, stock_uom, description.
    """
    item_code = get_item_variant(mc_doc.milk_type, mc_doc.fat)
    
    # Fetch required fields from Item master
    item_doc = frappe.get_doc("Item", item_code)

    return {
        "item_code": item_code,
        "item_name": item_doc.item_name,
        "qty": mc_doc.qty,
        "uom": "Litre",
        "stock_uom": item_doc.stock_uom or "Litre",
        "rate": mc_doc.rate,
        "amount": mc_doc.total_amount,
        "warehouse": "Dairy Products - SD",
        "milk_collection": mc_doc.name,
        "shift": mc_doc.shift,
        "description": item_doc.description
    }

@frappe.whitelist()
def make_purchase_receipt(source_name, target_doc=None):
    """
    Maps one Milk Collection → Purchase Receipt draft with all item fields prefilled.
    """
    def set_missing_values(source, target):
        pr_item = build_pr_item(source)
        target.append("items", pr_item)
        target.supplier = source.farmer_supplier
        target.posting_date = source.collection_date

    doc = get_mapped_doc(
        "Milk Collection",
        source_name,
        {
            "Milk Collection": {
                "doctype": "Purchase Receipt"
            }
        },
        target_doc,
        set_missing_values
    )
    return doc


@frappe.whitelist()
def make_bulk_purchase_receipt(docnames, target_doc=None):
    """
    Maps multiple Milk Collection docs → single Purchase Receipt draft
    with all item fields prefilled.
    """
    docnames = json.loads(docnames)
    if not docnames:
        frappe.throw("No Milk Collection selected.")

    first_mc = frappe.get_doc("Milk Collection", docnames[0])

    def set_missing_values(source, target):
        pr_item = build_pr_item(source)
        target.append("items", pr_item)
        target.supplier = source.farmer_supplier
        target.posting_date = source.collection_date

    # Create PR draft from first MC
    pr_doc = get_mapped_doc(
        "Milk Collection",
        docnames[0],
        {
            "Milk Collection": {
                "doctype": "Purchase Receipt"
            }
        },
        target_doc,
        set_missing_values
    )

    # Append remaining Milk Collections
    for name in docnames[1:]:
        mc_doc = frappe.get_doc("Milk Collection", name)
        pr_item = build_pr_item(mc_doc)
        pr_doc.append("items", pr_item)

    return pr_doc


@frappe.whitelist()
def get_rate(fat, milk_type, collection_date):
    fat = float(fat)

    # print(f'\n\n\n{milk_type}, {collection_date}\n\n\n')

    rate_chart = frappe.get_all(
        "Milk Rate Chart",
        filters={
            "milk_type": milk_type,
            "rate_updated_on": ("<=", collection_date)
        },
        order_by="rate_updated_on desc",
        limit=1
    )

    if not rate_chart:
        return None

    chart_doc = frappe.get_doc("Milk Rate Chart", rate_chart[0].name)


    for row in chart_doc.rate_table:
        if row.from_fat < fat  <= row.to_fat :
            return row.rate

    return None



@frappe.whitelist()
def update_mc_on_pr_submit(doc, method=None):
    """
    After PR is submitted, update all linked Milk Collection records
    """
    for item in doc.items:
        mc_name = item.get("milk_collection")
        if mc_name:
            frappe.db.set_value("Milk Collection", mc_name, "purchase_receipt", doc.name)

@frappe.whitelist()
def clear_mc_on_pr_cancel(doc, method=None):
    for item in doc.items:
        mc_name = item.get("milk_collection")
        if mc_name:
            frappe.db.set_value("Milk Collection", mc_name, "purchase_receipt", None)



@frappe.whitelist()
def get_latest_milk_rate(milk_type, date):

    chart = frappe.get_last_doc(
        "Milk Sales Chart",
        filters={"rate_updated_on": ["<=", date]},
        order_by="rate_updated_on desc"
    )

    # print(f'\n\n\n{chart}\n\n\n')

    if not chart:
        return

    rate = frappe.db.get_value(
        "Milk Sales Rate Details",
        {
            "parent": chart.name,
            "milk_type": milk_type
        },
        "rate"
    )

    return rate



@frappe.whitelist()
def make_sales_invoice(source_name, target_doc=None):

    def set_missing_values(source, target):
        target.is_pos = 1 if source.is_retail else 0
        target.update_stock = 1

    def map_items(source, target):

            target.append("items", {
                "item_code": source.milk_type,
                "qty": source.qty,
                "rate": source.rate,
                "amount": source.total_amount,
                "warehouse": "Dairy Products - SD"
            })

    doc = get_mapped_doc(
        "Milk Sale",
        source_name,
        {
            "Milk Sale": {
                "doctype": "Sales Invoice",
                "field_map": {
                    "customer": "customer",
                    "date": "posting_date"
                }
            }
        },
        target_doc,
        set_missing_values
    )

    map_items(frappe.get_doc("Milk Sale", source_name), doc)


    return doc


def update_ms_on_SI_submit(doc, method=None):
    """
    After Sales Invoice submit, update linked Milk Sale
    """

    if not doc.get("custom_milk_sale_ref"):
        return

    frappe.db.set_value(
        "Milk Sale",
        doc.custom_milk_sale_ref,
        {
            "sales_invoice": doc.name,
        }
    )