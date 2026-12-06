frappe.listview_settings["Evolve Care Case"] = {
    add_fields: ["status", "hold_reference"],
    get_indicator(doc) {
        if (doc.hold_reference) return [__("On hold"), "red", "hold_reference,is,set"];
        const colors = {"Registered": "blue", "In Custody": "orange", "Released": "green", "Completed": "gray"};
        return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
    }
};
