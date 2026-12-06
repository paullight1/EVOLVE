frappe.listview_settings["Evolve Guard Shift"] = {
    add_fields: ["status"],
    get_indicator(doc) {
        const colors = {"Scheduled":"blue","Active":"orange","Completed":"green","Aborted":"red"};
        return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
    }
};
