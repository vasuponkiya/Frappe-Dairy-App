frappe.listview_settings['Milk Collection'] = {
    onload: function (listview) {
        listview.page.add_inner_button('Create Bulk PR', function () {

            let selected = listview.get_checked_items();

            if (!selected.length) {
                frappe.msgprint("Select records");
                return;
            }

            frappe.call({
                method: "dairy_app.dairy_management_app.api.make_bulk_purchase_receipt",
                args: {
                    docnames: selected.map(d => d.name)
                },
                callback: function (r) {
                    if (r.message) {
                        frappe.model.sync(r.message);
                        frappe.set_route("Form", r.message.doctype, r.message.name);
                    }
                }
            });

        });
    }
};