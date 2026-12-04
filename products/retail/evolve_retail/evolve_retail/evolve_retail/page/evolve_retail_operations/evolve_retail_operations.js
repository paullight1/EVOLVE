/* Evolve Retail: native Desk page. Never writes transaction records. */
frappe.pages["evolve-retail-operations"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper, title: __("Evolve Retail Operations"), single_column: true
  });
  const today = frappe.datetime.get_today();
  const company = page.add_field({ fieldtype: "Link", fieldname: "company", label: __("Company"), options: "Company",
    default: frappe.defaults.get_user_default("Company"), reqd: 1, get_query: () => ({ filters: { is_group: 0 } }) });
  const from = page.add_field({ fieldtype: "Date", fieldname: "from_date", label: __("From"), default: today, reqd: 1 });
  const to = page.add_field({ fieldtype: "Date", fieldname: "to_date", label: __("To"), default: today, reqd: 1 });
  const warehouse = page.add_field({ fieldtype: "Link", fieldname: "warehouse", label: __("Warehouse (optional)"),
    options: "Warehouse", get_query: () => ({ filters: { company: company.get_value(), is_group: 0, disabled: 0 } }) });
  const threshold = page.add_field({ fieldtype: "Float", fieldname: "threshold", label: __("Low-stock threshold"), default: 5 });
  company.df.change = () => warehouse.set_value("");

  const root = document.createElement("div");
  root.className = "p-3";
  page.main[0].appendChild(root);
  function element(tag, text, cls, parent = root) {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = String(text);
    if (cls) node.className = cls;
    parent.appendChild(node);
    return node;
  }
  function link(doctype, name) {
    const button = document.createElement("button");
    button.type = "button"; button.className = "btn btn-link p-0"; button.textContent = name || "—";
    button.addEventListener("click", () => frappe.set_route("Form", doctype, name));
    return button;
  }
  function table(parent, headings, rows) {
    if (!rows.length) { element("p", __("No visible records match."), "text-muted", parent); return; }
    const box = element("div", null, "table-responsive", parent);
    const t = element("table", null, "table table-bordered table-sm", box);
    const tr = element("tr", null, "", element("thead", null, "", t));
    headings.forEach(h => element("th", __(h), "", tr));
    const body = element("tbody", null, "", t);
    rows.forEach(row => {
      const r = element("tr", null, "", body);
      row.forEach(value => {
        const cell = element("td", null, "", r);
        if (value instanceof Node) cell.appendChild(value);
        else cell.textContent = value == null ? "—" : String(value);
      });
    });
  }
  function section(title, data, subtitle) {
    const box = element("section", null, "border rounded p-3 mb-4");
    element("h4", __(title), "mb-2", box);
    if (subtitle) element("p", __(subtitle), "text-muted", box);
    if (data.state !== "ok") { element("p", __(data.message), "text-muted", box); return null; }
    if (data.partial) element("p", __("Showing a limited list. Additional visible records exist."), "text-warning", box);
    return box;
  }
  function render(data) {
    root.replaceChildren();
    element("p", data.company + " · " + data.from_date + " → " + data.to_date, "text-muted");
    element("p", __("All figures reflect only records you have permission to read. Review native records before closing or posting."), "text-muted");
    let box = section("Sales and returns", data.sales, "Submitted POS activity, including tax before cash rounding; not cash receipts or GL revenue.");
    if (box) {
      const totals = data.sales.totals;
      const metrics = element("div", null, "row mb-3", box);
      for (const [label, value] of [["Sales", totals.sales], ["Returns", totals.returns],
        ["Net invoice activity", data.currency + " " + totals.net_amount]]) {
        const col = element("div", null, "col-sm-4 mb-2", metrics);
        element("small", __(label), "text-muted", col); element("h3", value, "mb-1", col);
      }
      table(box, ["Date", "POS profile", "Sales", "Returns", "Sales amount", "Return amount", "Net amount"],
        data.sales.breakdown.map(r => [r.date, r.profile, r.sales, r.returns,
          data.currency + " " + r.sales_amount, data.currency + " " + r.return_amount, data.currency + " " + r.net_amount]));
    }
    box = section("Shift closing review", data.closing, "Recorded payment-mode amounts per close. Draft, queued and failed entries are not reconciled.");
    if (box) {
      const rows = [];
      for (const e of data.closing.entries) {
        const modes = e.modes.length ? e.modes : [{}];
        for (const m of modes) rows.push([link("POS Closing Entry", e.name), e.date, e.profile, e.user,
          e.status, e.needs_review ? __("Review") : __("Submitted"), m.mode, m.expected, m.counted, m.difference]);
      }
      table(box, ["Closing entry", "Date", "POS profile", "Cashier", "Status", "Review", "Payment mode", "Expected", "Counted", "Recorded difference"], rows);
    }
    box = section("Currently open shifts", data.open, "Current status, independent of the selected date range.");
    if (box) table(box, ["Opening entry", "POS profile", "Cashier", "Opened"],
      data.open.entries.map(r => [link("POS Opening Entry", r.name), r.pos_profile, r.user, r.period_start_date]));
    box = section("Current low stock", data.stock, "Recorded warehouse bins at or below the selected threshold. Not an historical or reorder forecast.");
    if (box) table(box, ["Item", "Actual quantity", "Projected quantity", "Stock UOM"],
      data.stock.entries.map(r => [link("Item", r.item_code), r.actual_qty, r.projected_qty, r.stock_uom]));
  }
  let revision = 0;
  async function refresh() {
    const request = ++revision;
    root.replaceChildren();
    if (!company.get_value() || !from.get_value() || !to.get_value()) {
      element("p", __("Choose a company and date range, then refresh."), "text-muted"); return;
    }
    element("p", __("Loading authorized operational records…"), "text-muted");
    try {
      const response = await frappe.call({
        method: "evolve_retail.operations.review", type: "POST",
        args: { company: company.get_value(), from_date: from.get_value(), to_date: to.get_value(),
          warehouse: warehouse.get_value() || null, threshold: threshold.get_value() ?? 5 }
      });
      if (request !== revision) return;
      if (!response.message) throw new Error("Empty response");
      render(response.message);
    } catch {
      if (request === revision) {
        root.replaceChildren();
        element("p", __("Unable to load this review. Check your permissions, filters or connection, and retry."), "text-danger");
      }
    }
  }
  page.set_primary_action(__("Refresh review"), refresh, "refresh");
  page.set_secondary_action(__("Open POS"), () => frappe.set_route("point-of-sale"));
  element("p", __("Select a company and date range, then choose Refresh review."), "text-muted");
};
