import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

class EvolveGuardCheckpoint(Document):
    def before_naming(self):
        try:
            self.checkpoint_code = text(self.checkpoint_code, "Checkpoint code")
        except RuleViolation as exc:
            frappe.throw(str(exc))

    def validate(self):
        require_access("guard", manager=True)
        try:
            self.checkpoint_name = text(self.checkpoint_name, "Checkpoint label")
        except RuleViolation as exc:
            frappe.throw(str(exc))
        if not self.is_new() and any(self.has_value_changed(key) for key in ("checkpoint_code", "post")):
            frappe.throw("Checkpoint identity cannot be changed. Disable it and create another.")
        post = frappe.get_doc("Evolve Guard Post", self.post, for_update=True)
        post.check_permission("read")
        if self.enabled and not post.enabled:
            frappe.throw("An enabled checkpoint requires an active post.")

    def on_trash(self):
        deny_delete()
