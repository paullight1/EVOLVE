import frappe
from frappe.model.document import Document

from evolve_care.operations import roles, site_profile
from evolve_care.policy import RuleViolation, reference_text


class EvolveCareBay(Document):
    def before_naming(self):
        try:
            self.bay_code = reference_text(self.bay_code, "Storage bay code")
        except RuleViolation as exc:
            frappe.throw(str(exc))

    def validate(self):
        if site_profile() != "mortuary" or not roles():
            frappe.throw("Only mortuary supervisors may configure storage.", frappe.PermissionError)
        try:
            self.bay_code = reference_text(self.bay_code, "Storage bay code")
            self.location = reference_text(self.location, "Storage location")
        except RuleViolation as exc:
            frappe.throw(str(exc))
        if self.is_new():
            if self.occupied_case:
                frappe.throw("New storage bays must be empty.")
        elif self.has_value_changed("occupied_case") or self.has_value_changed("bay_code"):
            frappe.throw("Storage assignment and bay code cannot be edited directly.")
        if self.occupied_case and not self.enabled:
            frappe.throw("Transfer or release the case before disabling this bay.")
        if self.occupied_case and not self.is_new() and self.has_value_changed("location"):
            frappe.throw("Occupied storage location cannot be edited.")

    def on_trash(self):
        frappe.throw("Disable unused storage bays instead of deleting them.")
