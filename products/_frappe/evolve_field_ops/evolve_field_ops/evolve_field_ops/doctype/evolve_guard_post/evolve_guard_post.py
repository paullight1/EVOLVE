import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

class EvolveGuardPost(Document):
    def before_naming(self):
        try:
            self.post_code = text(self.post_code, "Post code")
        except RuleViolation as exc:
            frappe.throw(str(exc))

    def validate(self):
        require_access("guard", manager=True)
        try:
            self.post_name = text(self.post_name, "Post name")
            self.location = text(self.location, "Site location")
        except RuleViolation as exc:
            frappe.throw(str(exc))
        if not self.is_new() and self.has_value_changed("post_code"):
            frappe.throw("Post code cannot be changed.")

    def on_trash(self):
        deny_delete()
