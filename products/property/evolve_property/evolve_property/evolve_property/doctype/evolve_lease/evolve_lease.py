import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class EvolveLease(Document):
    def validate(self):
        if self.start_date and self.end_date and getdate(self.end_date) < getdate(self.start_date):
            frappe.throw("The lease end date must be on or after its start date.")
        if self.periodic_rent is None or self.periodic_rent <= 0:
            frappe.throw("Periodic rent must be greater than zero.")

