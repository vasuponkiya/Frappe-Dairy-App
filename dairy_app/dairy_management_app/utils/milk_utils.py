import frappe

def get_milk_quality(fat):
    if 3.0 <= fat <= 5.5:
        return "Low Fat(3.0 - 5.5)"
    elif 5.5 < fat <= 7.5:
        return "Medium Fat(5.5-7.5)"
    elif fat > 7.5:
        return "High Fat(> 7.5)"
    else:
        frappe.throw("Invalid FAT value")


def get_item_variant(milk_type, fat):
    quality = get_milk_quality(fat)
    # print(f'\n\n\n{quality}\n\n\n')

    items = frappe.get_all(
        "Item",
        filters={"variant_of": "Milk"},
        fields=["name"]
    )

    for item in items:
        doc = frappe.get_doc("Item", item.name)
        attrs = {a.attribute: a.attribute_value for a in doc.attributes}
        print(f'\n\n\n{attrs}\n\n\n')
        if attrs.get("Milk Type") == milk_type and attrs.get("Milk Quality") == quality:
            return doc.name

    frappe.throw("Matching item variant not found")