app_name = "evolve_branding"
app_title = "Evolve"
app_publisher = "Evolve"
app_description = "Evolve business software profiles, presentation and identity"
app_license = "MIT"
app_logo_url = "/assets/evolve_branding/images/evolve-mark.svg"

app_include_css = ["/assets/evolve_branding/css/evolve.css"]
app_include_js = ["/assets/evolve_branding/js/evolve-brand.js"]
web_include_css = app_include_css
web_include_js = app_include_js

extend_bootinfo = "evolve_branding.branding.extend_bootinfo"
update_website_context = "evolve_branding.branding.update_website_context"
after_install = "evolve_branding.install.apply_branding"
after_migrate = "evolve_branding.install.apply_branding"

website_context = {
    "favicon": app_logo_url,
    "splash_image": app_logo_url,
}

