"""Read-only, permission-aware operational summaries for Evolve Retail."""

from datetime import date
from decimal import Decimal, InvalidOperation
from collections import defaultdict

import frappe

MANAGER_ROLES = frozenset({"Sales Manager", "Accounts Manager", "Stock Manager", "System Manager"})
INVOICE_LIMIT = 10000
CLOSE_LIMIT = 100
OPEN_LIMIT = 100
BIN_LIMIT = 500
INVOICE_FIELDS = ["name", "posting_date", "pos_profile", "is_return", "base_grand_total"]


def denied():
    return {"state": "unavailable", "message": "This section requires native read permissions."}


def invalid(message):
    frappe.throw(message, frappe.ValidationError)


def check_manager():
    if frappe.conf.get("evolve_profile") != "retail":
        frappe.throw("Retail Operations is available only on the retail profile.", frappe.PermissionError)
    if frappe.session.user == "Guest" or (
        frappe.session.user != "Administrator" and not MANAGER_ROLES.intersection(frappe.get_roles())
    ):
        frappe.throw("Retail manager access required.", frappe.PermissionError)


def parse_date(value):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError
        result = date.fromisoformat(value)
        if result.isoformat() != value:
            raise ValueError
        return result
    except (TypeError, ValueError):
        invalid("Use dates in YYYY-MM-DD format.")


def number(value):
    """Reject missing, masked or non-finite values, rather than silently reporting zero."""
    try:
        result = Decimal(str(value))
        if not result.is_finite():
            raise InvalidOperation
        return result
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Unreadable numeric value") from None


def amount(value):
    return format(value, "f")


def validate_filters(company, from_date, to_date, warehouse, threshold):
    if not isinstance(company, str) or not company.strip() or len(company) > 140:
        invalid("Select a company.")
    start, end = parse_date(from_date), parse_date(to_date)
    if not 0 <= (end - start).days <= 30:
        invalid("Choose an inclusive date range of 1 to 31 days.")
    if warehouse and (not isinstance(warehouse, str) or len(warehouse) > 140):
        invalid("Select a warehouse.")
    try:
        level = number(threshold)
        if not 0 <= level <= 1000000:
            raise ValueError
    except ValueError:
        invalid("Low-stock threshold must be a finite number between 0 and 1,000,000.")
    return start.isoformat(), end.isoformat(), level


def visible_rows(doctype, filters, fields, limit, order_by):
    if not frappe.has_permission(doctype, "read"):
        raise frappe.PermissionError
    rows = frappe.get_list(
        doctype, filters=filters, fields=fields, order_by=order_by,
        limit_page_length=limit + 1,
    )
    return rows[:limit], len(rows) > limit


def permitted_company(company):
    rows, _ = visible_rows(
        "Company", {"name": company, "is_group": 0},
        ["name", "default_currency"], 1, "name asc",
    )
    if not rows:
        frappe.throw("Company is not available to this user.", frappe.PermissionError)
    currency = rows[0].get("default_currency")
    if not currency:
        frappe.throw("Company currency is not available to this user.", frappe.PermissionError)
    return currency


def summarize_sales(rows):
    """Aggregate signed submitted document activity without rounding or cross-currency mixing."""
    groups = defaultdict(lambda: {"sales": 0, "returns": 0, "sales_amount": Decimal(0),
                                  "return_amount": Decimal(0)})
    for row in rows:
        # Missing fields may indicate custom field-level restrictions.
        if "is_return" not in row or "pos_profile" not in row or "posting_date" not in row:
            raise ValueError("Unreadable invoice fields")
        is_return = row["is_return"]
        if is_return not in (0, 1, False, True, "0", "1"):
            raise ValueError("Unreadable return flag")
        key = (str(row["posting_date"]), row["pos_profile"] or "(unassigned)")
        group = groups[key]
        value = number(row.get("base_grand_total"))
        if is_return in (1, True, "1"):
            group["returns"] += 1
            group["return_amount"] += value
        else:
            group["sales"] += 1
            group["sales_amount"] += value

    def render(group):
        return {
            "sales": group["sales"], "returns": group["returns"],
            "sales_amount": amount(group["sales_amount"]),
            "return_amount": amount(group["return_amount"]),
            "net_amount": amount(group["sales_amount"] + group["return_amount"]),
        }

    total = {"sales": 0, "returns": 0, "sales_amount": Decimal(0), "return_amount": Decimal(0)}
    breakdown = []
    for (day, profile), group in sorted(groups.items()):
        for key in total:
            total[key] += group[key]
        breakdown.append({"date": day, "profile": profile, **render(group)})
    return {"state": "ok", "totals": render(total), "breakdown": breakdown}


def sales_section(company, start, end):
    common = {"company": company, "docstatus": 1, "is_pos": 1, "posting_date": ["between", [start, end]]}
    # POS Invoice originals remain authoritative for activity after consolidation.
    # Direct Sales Invoice mode has its own original documents; generated
    # consolidated Sales Invoices are excluded regardless of current POS settings.
    pos, pos_over = visible_rows("POS Invoice", common, INVOICE_FIELDS, INVOICE_LIMIT, "posting_date asc, name asc")
    direct, direct_over = visible_rows(
        "Sales Invoice", {**common, "is_created_using_pos": 1, "is_consolidated": 0},
        INVOICE_FIELDS, INVOICE_LIMIT, "posting_date asc, name asc",
    )
    if pos_over or direct_over:
        return {"state": "limit", "message": "Too many visible invoices. Narrow the date range; totals withheld."}
    try:
        return summarize_sales([*pos, *direct])
    except ValueError:
        return {"state": "unavailable", "message": "Required invoice amounts or fields are unreadable; totals withheld."}


def closing_section(company, start, end):
    entries, over = visible_rows(
        "POS Closing Entry", {"company": company, "docstatus": ["<", 2], "posting_date": ["between", [start, end]]},
        ["name"], CLOSE_LIMIT, "posting_date desc, name desc",
    )
    results = []
    for entry in entries:
        doc = frappe.get_doc("POS Closing Entry", entry["name"])
        doc.check_permission("read")
        doc.apply_fieldlevel_read_permissions()
        # A concurrent change could move the record outside our original scope.
        if doc.company != company or not start <= str(doc.posting_date) <= end or doc.docstatus == 2:
            continue
        if not doc.status or not doc.pos_profile:
            raise frappe.PermissionError
        reconciled = doc.docstatus == 1 and doc.status == "Submitted"
        modes = []
        for row in doc.payment_reconciliation or []:
            if not row.mode_of_payment:
                raise frappe.PermissionError
            try:
                expected, counted, recorded = (number(row.get(f)) for f in ("expected_amount", "closing_amount", "difference"))
            except ValueError:
                raise frappe.PermissionError from None
            # Preserve the native discrepancy rather than change accounting data.
            modes.append({"mode": row.mode_of_payment, "expected": amount(expected),
                          "counted": amount(counted), "difference": amount(recorded),
                          "needs_review": bool(reconciled and (recorded != 0 or counted != expected))})
        results.append({"name": doc.name, "date": str(doc.posting_date), "profile": doc.pos_profile,
                        "user": doc.user, "status": doc.status, "reconciled": reconciled,
                        "needs_review": not reconciled or any(m["needs_review"] for m in modes),
                        "modes": modes})
    return {"state": "ok", "partial": over, "entries": results}


def open_section(company):
    rows, over = visible_rows("POS Opening Entry", {"company": company, "status": "Open", "docstatus": 1},
                              ["name", "pos_profile", "user", "period_start_date"],
                              OPEN_LIMIT, "period_start_date asc, name asc")
    return {"state": "ok", "partial": over, "entries": rows}


def stock_section(company, warehouse, threshold):
    if not warehouse:
        return {"state": "selection", "message": "Select a warehouse to review current low stock."}
    rows, _ = visible_rows("Warehouse", {"name": warehouse, "company": company, "is_group": 0, "disabled": 0},
                           ["name"], 1, "name asc")
    if not rows:
        frappe.throw("Warehouse is not available in this company.", frappe.PermissionError)
    bins, over = visible_rows("Bin", {"warehouse": warehouse, "company": company, "actual_qty": ["<=", str(threshold)]},
                             ["name", "item_code", "stock_uom", "actual_qty", "projected_qty"],
                             BIN_LIMIT, "actual_qty asc, name asc")
    return {"state": "ok", "partial": over, "entries": bins}


def permitted_section(function, *args):
    try:
        return function(*args)
    except frappe.PermissionError:
        return denied()


@frappe.whitelist(methods=["POST"])
def review(company, from_date, to_date, warehouse=None, threshold=5):
    check_manager()
    start, end, level = validate_filters(company, from_date, to_date, warehouse, threshold)
    currency = permitted_company(company)
    return {
        "company": company, "currency": currency, "from_date": start, "to_date": end,
        "sales": permitted_section(sales_section, company, start, end),
        "closing": permitted_section(closing_section, company, start, end),
        "open": permitted_section(open_section, company),
        "stock": permitted_section(stock_section, company, warehouse, level),
    }
