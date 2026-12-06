frappe.ui.form.on("Evolve Guard Shift", {
    refresh(frm) {
        if (frm.is_new()) return;
        frm.disable_save();
        const doc = frm.doc;
        ["post", "employee", "planned_start", "planned_end"].forEach(f => frm.set_df_property(f, "read_only", 1));
        const manager = frappe.user.has_role("Evolve Guard Manager") ||
            frappe.user.has_role("System Manager") || frappe.session.user === "Administrator";
        const assigned = doc.assigned_user === frappe.session.user;
        const parse = value => {try {return JSON.parse(value || "[]");} catch {return [];}};
        const plan = parse(doc.checkpoint_plan), visits = parse(doc.visited_checkpoints), pending = parse(doc.pending_incidents);
        const outstanding = plan.filter(id => !visits.includes(id));
        frm.dashboard.set_headline_alert(__("{0} of {1} checkpoints visited; {2} unresolved incidents",
            [visits.length, plan.length, pending.length]), "blue");
        frm.add_custom_button(__("Patrol history"), () => {
            frappe.route_options = {operation: doc.name};
            frappe.set_route("List", "Evolve Guard Event");
        });
        if (manager) {
            frm.add_custom_button(__("Posts"), () => frappe.set_route("List", "Evolve Guard Post"));
            frm.add_custom_button(__("Checkpoints"), () => frappe.set_route("List", "Evolve Guard Checkpoint"));
        }
        const add = (action, extra = []) => frm.add_custom_button(__(action), () => {
            const revision = frm.doc.revision;
            frappe.prompt([{fieldname: "reference", label: __("Evidence / reason reference"), fieldtype: "Data", reqd: 1},
                ...extra], values => frappe.call({
                method: "evolve_field_ops.operations.perform_action", type: "POST",
                args: {kind: "guard", name: doc.name, action, expected_revision: revision, ...values},
                freeze: true
            }).then(() => frm.reload_doc()), __(action), __("Record"));
        }, __("Patrol operations"));
        if (assigned && doc.status === "Scheduled") add("Start");
        if (assigned && doc.status === "Active") {
            if (outstanding.length) add("Visit", [{fieldname: "checkpoint", label: __("Checkpoint"),
                fieldtype: "Select", options: outstanding.join("\n"), reqd: 1}]);
            add("Incident", [{fieldname: "detail", label: __("Incident summary"), fieldtype: "Data", reqd: 1}]);
            if (!outstanding.length) add("Finish");
        }
        if (manager && ["Scheduled", "Active"].includes(doc.status)) add("Abort");
        if (manager && pending.length) add("Resolve Incident", [{fieldname: "incident", label: __("Unresolved incident"),
            fieldtype: "Select", options: pending.join("\n"), reqd: 1}]);
    }
});
