app_name = "evolve_field_ops"
app_title = "Evolve Field Operations"
app_publisher = "Evolve"
app_description = "Waste collection and security patrol operations"
app_license = "MIT"
required_apps = ["erpnext"]
before_install = "evolve_field_ops.install.before_install"

_DOCTYPES = (
    "Evolve Waste Route", "Evolve Waste Bin", "Evolve Waste Pickup", "Evolve Waste Event",
    "Evolve Guard Post", "Evolve Guard Checkpoint", "Evolve Guard Shift", "Evolve Guard Event",
)
permission_query_conditions = {name: "evolve_field_ops.access.query_conditions" for name in _DOCTYPES}
has_permission = {name: "evolve_field_ops.access.document_permission" for name in _DOCTYPES}
