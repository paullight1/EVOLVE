frappe.listview_settings["Evolve Waste Pickup"] = {
    add_fields: ["status"],
    get_indicator(doc) {
        const colors = {"Scheduled":"blue","Missed":"red","Collected":"orange","Disposed":"green"};
        return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
    }
};
