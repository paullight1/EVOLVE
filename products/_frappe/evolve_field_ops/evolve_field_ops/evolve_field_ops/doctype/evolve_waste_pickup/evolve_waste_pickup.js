frappe.ui.form.on("Evolve Waste Pickup", {
    refresh(frm) {
        if (frm.is_new()) return;
        frm.disable_save();
        const doc = frm.doc;
        const manager = frappe.user.has_role("Evolve Waste Manager") ||
            frappe.user.has_role("System Manager") || frappe.session.user === "Administrator";
        frm.add_custom_button(__("Collection history"), () => {
            frappe.route_options = {operation: doc.name};
            frappe.set_route("List", "Evolve Waste Event");
        });
        frm.add_custom_button(__("Routes"), () => frappe.set_route("List", "Evolve Waste Route"));
        frm.add_custom_button(__("Bins"), () => frappe.set_route("List", "Evolve Waste Bin"));
        const add = (action, extra = []) => frm.add_custom_button(__(action), () => {
            const revision = frm.doc.revision;
            frappe.prompt([{fieldname: "reference", label: __("Evidence reference"), fieldtype: "Data", reqd: 1},
                ...extra], values => frappe.call({
                method: "evolve_field_ops.operations.perform_action", type: "POST",
                args: {kind: "waste", name: doc.name, action, expected_revision: revision, ...values},
                freeze: true
            }).then(() => frm.reload_doc()), __(action), __("Record"));
        }, __("Operations"));
        if (doc.status === "Scheduled") {
            add("Collect");
            add("Miss", [{fieldname: "detail", label: __("Reason"), fieldtype: "Data", reqd: 1}]);
        }
        if (manager && doc.status === "Missed") add("Retry");
        if (manager && ["Scheduled", "Missed"].includes(doc.status) && !doc.dispatch_reference) add("Dispatch Reference");
        if (doc.status === "Collected") add("Dispose", [
            {fieldname: "gross_grams", label: __("Gross weight (grams)"), fieldtype: "Int", reqd: 1},
            {fieldname: "tare_grams", label: __("Tare weight (grams)"), fieldtype: "Int", reqd: 1, default: 0},
            {fieldname: "detail", label: __("Disposal site"), fieldtype: "Data", reqd: 1}
        ]);
        if (manager && doc.status === "Disposed" && !doc.sales_invoice) add("Link Invoice", [
            {fieldname: "invoice", label: __("Submitted sales invoice"), fieldtype: "Link", options: "Sales Invoice",
             reqd: 1, get_query: () => ({filters: {customer: doc.customer, docstatus: 1, is_return: 0}})}
        ]);
    }
});
