import frappe
from frappe.model.document import Document

from evolve_care.operations import CONTROLLED, IDENTITY, event, roles, site_profile
from evolve_care.policy import RuleViolation, reference_text


class EvolveCareCase(Document):
    def validate(self):
        profile = site_profile()
        roles()
        if self.is_new():
            try:
                for key in ("case_reference", "deceased_name", "contact_name"):
                    self.set(key, reference_text(self.get(key), key.replace("_", " ").title()))
            except RuleViolation as exc:
                frappe.throw(str(exc))
            if self.status not in (None, "", "Registered") or any(
                self.get(key) for key in CONTROLLED if key not in ("profile", "status", "revision")
            ) or self.revision not in (None, 0, "0"):
                frappe.throw("New cases must start registered without custody or authorization.")
            if self.profile and self.profile != profile:
                frappe.throw("Case profile must match the site.")
            self.profile = profile
            self.status = "Registered"
            self.revision = 0
            return
        if self.profile != profile:
            frappe.throw("Case profile must match the site.")
        if any(self.has_value_changed(key) for key in (*IDENTITY, *CONTROLLED)):
            frappe.throw("Case records are immutable after registration. Use a recorded care action.")

    def after_insert(self):
        event(self, "Register", self.case_reference)

    def on_trash(self):
        frappe.throw("Care case deletion is disabled. Follow the organization's approved retention procedure.")
