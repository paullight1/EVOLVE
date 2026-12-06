frappe.ui.form.on("Evolve Guard Post", {
    refresh(frm) {
        if (frm.is_new()) return;
        for (const [label, type] of [[__("Checkpoints"), "Evolve Guard Checkpoint"], [__("Shift roster"), "Evolve Guard Shift"]]) {
            frm.add_custom_button(label, () => {
                frappe.route_options = {post: frm.doc.name};
                frappe.set_route("List", type);
            });
        }
    }
});
