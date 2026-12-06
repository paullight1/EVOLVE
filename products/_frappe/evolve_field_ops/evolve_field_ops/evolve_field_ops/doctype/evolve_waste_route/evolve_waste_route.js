frappe.ui.form.on("Evolve Waste Route", {
    refresh(frm) {
        if (frm.is_new()) return;
        frm.add_custom_button(__("Route bins"), () => {
            frappe.route_options = {route: frm.doc.name};
            frappe.set_route("List", "Evolve Waste Bin");
        });
        frm.add_custom_button(__("Collection jobs"), () => {
            frappe.route_options = {route: frm.doc.name};
            frappe.set_route("List", "Evolve Waste Pickup");
        });
        if (!frm.doc.enabled || !(frappe.user.has_role("Evolve Waste Manager") ||
            frappe.user.has_role("System Manager") || frappe.session.user === "Administrator")) return;
        frm.add_custom_button(__("Generate collection day"), () => frappe.prompt([
            {fieldname: "date", label: __("Service date"), fieldtype: "Date", reqd: 1,
             default: frappe.datetime.get_today()}
        ], values => frappe.call({
            method: "evolve_field_ops.operations.generate_pickups", type: "POST",
            args: {route: frm.doc.name, date: values.date}, freeze: true
        }).then(r => {
            frappe.show_alert({message: __("Created {0}; already scheduled {1}",
                [r.message.created, r.message.existing]), indicator: "green"});
            frappe.route_options = {route: frm.doc.name, service_date: r.message.service_date};
            frappe.set_route("List", "Evolve Waste Pickup");
        }), __("Generate collection day"), __("Generate")));
    }
});
