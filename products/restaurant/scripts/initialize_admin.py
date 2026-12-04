"""Executed by Odoo shell after the initial database installation."""
import os

password = os.environ.get("EVOLVE_ADMIN_PASSWORD", "")
email = os.environ.get("EVOLVE_ADMIN_EMAIL", "")
if len(password) < 20 or password.startswith("replace-") or "@" not in email:
    raise SystemExit("Set EVOLVE_ADMIN_EMAIL and a random EVOLVE_ADMIN_PASSWORD of at least 20 characters.")
admin = env.ref("base.user_admin")
admin.write({"login": email, "password": password})
company = env.ref("base.main_company")
if company.name in ("My Company", "YourCompany"):
    company.name = "Evolve Restaurant"
env.cr.commit()
print("Evolve Restaurant administrator initialized. Credentials were not printed.")
