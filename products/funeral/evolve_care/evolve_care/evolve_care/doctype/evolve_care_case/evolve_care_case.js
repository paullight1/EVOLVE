frappe.ui.form.on("Evolve Care Case", {
    refresh(frm) {
        if (frm.is_new()) {
            const profile = frappe.boot.evolve_branding?.id;
            frm.toggle_display("service_section", profile === "funeral");
            frm.toggle_display("current_bay", profile === "mortuary");
            return;
        }
        frm.disable_save();
        ["case_reference", "deceased_name", "contact_name", "contact_phone"].forEach(
            field => frm.set_df_property(field, "read_only", 1)
        );
        const doc = frm.doc;
        const funeral = doc.profile === "funeral";
        const mortuary = doc.profile === "mortuary";
        const supervisor = frappe.user.has_role("Evolve Care Supervisor") ||
            frappe.user.has_role("System Manager") || frappe.session.user === "Administrator";
        const staff = supervisor || frappe.user.has_role("Evolve Care Operator");
        frm.toggle_display("current_bay", mortuary);
        frm.toggle_display("service_section", funeral);
        frm.add_custom_button(__("Custody history"), () => {
            frappe.route_options = {care_case: doc.name};
            frappe.set_route("List", "Evolve Care Event");
        });
        if (mortuary) frm.add_custom_button(__("Storage bays"), () =>
            frappe.set_route("List", "Evolve Care Bay"));
        if (!staff || doc.status === "Completed") return;
        const add = (action, group, fields = []) => frm.add_custom_button(__(action), () => {
            const revision = frm.doc.revision;
            frappe.prompt([
                {fieldname: "reference", label: __("Evidence / handoff reference"), fieldtype: "Data", reqd: 1,
                    description: __("Enter the verified record reference; do not enter sensitive medical details.")},
                ...fields
            ], values => frappe.call({
                method: "evolve_care.operations.perform_action", type: "POST",
                args: {case_name: doc.name, action, expected_revision: revision, ...values},
                freeze: true, freeze_message: __("Recording action…")
            }).then(() => frm.reload_doc()), __(action), __("Record action"));
        }, __(group));
        const active = ["Registered", "In Custody"].includes(doc.status);
        const bay = {fieldname: "bay", label: __("Storage bay"), fieldtype: "Link",
            options: "Evolve Care Bay", reqd: 1,
            get_query: () => ({filters: {enabled: 1, occupied_case: ["is", "not set"]}})};
        if (doc.status === "Registered") {
            if (funeral) add("Receive", "Custody");
            if (mortuary) add("Admit", "Custody", [bay]);
        }
        if (mortuary && doc.status === "In Custody") add("Transfer", "Custody", [bay]);
        if (supervisor && active) {
            add(doc.authorization_reference ? "Revoke Authorization" : "Authorize", "Authorization");
            add(doc.hold_reference ? "Clear Hold" : "Hold", "Authorization");
            if (doc.status === "In Custody" && doc.authorization_reference && !doc.hold_reference)
                add("Release", "Custody");
        }
        if (funeral) {
            add("Schedule Service", "Service", [
                {fieldname: "service_at", label: __("Service date and time"), fieldtype: "Datetime", reqd: 1},
                {fieldname: "location", label: __("Service location"), fieldtype: "Data", reqd: 1}
            ]);
            if (doc.status === "Released" && doc.authorization_reference && !doc.hold_reference && doc.service_at)
                add("Complete Service", "Service");
        }
    }
});
