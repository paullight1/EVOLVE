/** @odoo-module **/
// Copyright (c) 2026 Evolve. SPDX-License-Identifier: LGPL-3.0-or-later
import { registry } from "@web/core/registry";

registry.category("services").add("evolve_restaurant.brand", {
    dependencies: ["title"],
    start(env, { title }) {
        title.setParts({ evolve_product: "Evolve Restaurant" });
        return { name: "Evolve Restaurant" };
    },
});
