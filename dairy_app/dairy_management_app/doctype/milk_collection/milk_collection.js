// Copyright (c) 2026, vasu and contributors

frappe.ui.form.on('Milk Collection', {

    refresh: function (frm) {

        // Create PR Button
        if (frm.doc.docstatus === 1 && !frm.doc.purchase_receipt) {

            frm.add_custom_button('Create Purchase Receipt', () => {

                frappe.model.open_mapped_doc({
                    method: "dairy_app.dairy_management_app.api.make_purchase_receipt",
                    frm: frm
                });

            });
        }

        //  View PR Button
        if (frm.doc.purchase_receipt) {
            frm.add_custom_button('View Purchase Receipt', () => {
                frappe.set_route('Form', 'Purchase Receipt', frm.doc.purchase_receipt);
            });
        }
    },

    fat: validate_and_fetch,
    qty: validate_and_calculate,
    milk_type: validate_and_fetch,
    collection_date: validate_and_fetch

});


// Combined validation + fetch
function validate_and_fetch(frm) {

    if (frm.doc.fat < 0) {
        frappe.throw("FAT cannot be negative");
    }

    if (!frm.doc.fat || !frm.doc.milk_type || !frm.doc.collection_date) {
        return;
    }

    fetch_rate(frm);
}


// Quantity validation + calculation
function validate_and_calculate(frm) {

    if (frm.doc.qty <= 0) {
        frappe.throw("Quantity must be greater than 0");
    }

    calculate_amount(frm);
}


// Fetch Rate from Server
function fetch_rate(frm) {

    frappe.call({
        method: "dairy_app.dairy_management_app.api.get_rate",
        args: {
            fat: frm.doc.fat,
            milk_type: frm.doc.milk_type,
            collection_date: frm.doc.collection_date
        },
        freeze: true,
        freeze_message: "Fetching Rate...",
        callback: function (r) {

            if (r.message) {
                frm.set_value('rate', r.message);
                calculate_amount(frm);
            } else {
                frm.set_value('rate', 0);
                frm.set_value('total_amount', 0);
                frappe.msgprint("No matching rate found for this FAT");
            }
        }
    });
}


// Calculate Total Amount
function calculate_amount(frm) {

    let rate = frm.doc.rate || 0;
    let qty = frm.doc.qty || 0;

    frm.set_value('total_amount', rate * qty);
}
