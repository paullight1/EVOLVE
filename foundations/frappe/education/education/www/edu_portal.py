import frappe


def get_context(context):
	abbr = frappe.db.get_single_value(
		"Education Settings", "school_college_name_abbreviation"
	)
	logo = frappe.db.get_single_value("Education Settings", "school_college_logo")
	context.abbr = abbr or "Evolve School"
	context.logo = logo or "/assets/evolve_branding/images/evolve-mark.svg"
