# The official image supplies the matching system libraries and PDF tooling.
# The running application is the pinned source in core/, not the packaged Odoo executable.
FROM odoo:20.0
USER root
COPY core/ /opt/evolve/odoo/
COPY addons/ /opt/evolve/addons/
COPY scripts/ /opt/evolve/bin/
RUN chmod +x /opt/evolve/bin/entrypoint.sh \
    && chown -R odoo:odoo /opt/evolve /var/lib/odoo
USER odoo
ENTRYPOINT ["/opt/evolve/bin/entrypoint.sh"]
CMD []
