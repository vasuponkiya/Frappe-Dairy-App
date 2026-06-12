// Copyright (c) 2026, vasu and contributors
// For license information, please see license.txt

frappe.ui.form.on("Milk Sale", {
    refresh(frm) {
        if (frm.doc.docstatus === 1 && !frm.doc.sales_invoice) {

            frm.add_custom_button("Create Sales Invoice", () => {

                frappe.model.open_mapped_doc({
                    method: "dairy_app.dairy_management_app.api.make_sales_invoice",
                    frm: frm
                });

            });
        }

        if (frm.doc.sales_invoice) {
            frm.add_custom_button("View Sales Invoice", () => {
                frappe.set_route("Form", "Sales Invoice", frm.doc.sales_invoice);
            });
        }
    },

    customer: function (frm) {

        if (!frm.doc.customer) return;
        if (frm.doc.customer_group === "Retail") {
            frm.set_value("is_retail", 1);
        } else {
            frm.set_value("is_retail", 0);
        }
    },

    milk_type: fetch_rate,
    qty: calculate_amount

});


function fetch_rate(frm) {

    frappe.call({
        method: "dairy_app.dairy_management_app.api.get_latest_milk_rate",
        args: {
            milk_type: frm.doc.milk_type,
            date: frm.doc.date
        },
        callback: function (r) {
            if (!r.exc) {
                frm.doc.rate = r.message;
                frm.refresh_field("rate");
                calculate_amount(frm);
            }
        }
    });
}


function calculate_amount(frm) {

    let rate = frm.doc.rate || 0;
    let qty = frm.doc.qty || 0;

    frm.set_value('total_amount', rate * qty);
}
