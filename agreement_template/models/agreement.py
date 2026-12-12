# Copyright (C) 2018 - TODAY, Pavlov Media
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import AccessError


class Agreement(models.Model):
    _inherit = "agreement"

    template_id = fields.Many2one("agreement", domain=[("is_template", "=", True)])

    @api.model
    def _is_agreement_template_action(self, **options):
        """Tell whether the views are requested by the agreement template action.

        The web client only forwards ``lang`` and ``*_view_ref`` context keys to
        ``get_views``, so ``default_is_template`` never reaches the server from
        the client. The action id is passed along though, which makes it the
        reliable way to tell the template views from the agreement ones. The
        context is still honored for direct server side ``get_view`` calls.
        """
        if self.env.context.get("default_is_template"):
            return True
        action_id = self.env["ir.model.data"]._xmlid_to_res_id(
            "agreement.agreement_template_action", raise_if_not_found=False
        )
        return bool(action_id) and options.get("action_id") == action_id

    @api.model
    def _must_create_from_template(self, **options):
        """Agreements are created through the template wizard, templates aren't."""
        return self.env.user.has_group(
            "agreement.group_use_agreement_template"
        ) and not self._is_agreement_template_action(**options)

    @api.model
    def _must_hide_create(self, **options):
        """Tell whether the create button has to be removed from the views."""
        if self._is_agreement_template_action(**options):
            return not self._can_manage_templates()
        return self._must_create_from_template(**options)

    @api.model
    def _can_manage_templates(self):
        """Templates are a configuration matter, only managers write them."""
        return self.env.su or self.env.user.has_group(
            "agreement.group_agreement_manager"
        )

    @api.model
    def _check_template_access(self, vals_list, default=False):
        """Refuse to create templates or turn agreements into templates
        for users who are not agreement managers."""
        if self._can_manage_templates():
            return
        if any(vals.get("is_template", default) for vals in vals_list):
            raise AccessError(
                self.env._("Only agreement managers can create agreement templates.")
            )

    @api.model_create_multi
    def create(self, vals_list):
        self._check_template_access(
            vals_list, default=self.env.context.get("default_is_template", False)
        )
        return super().create(vals_list)

    def write(self, vals):
        self._check_template_access([vals])
        return super().write(vals)

    @api.model
    def _get_create_from_template_action_id(self):
        return self.env["ir.model.data"]._xmlid_to_res_id(
            "agreement_template.create_agreement_from_template_action",
            raise_if_not_found=False,
        )

    @api.model
    def _get_view_cache_key(self, view_id=None, view_type="form", **options):
        key = super()._get_view_cache_key(view_id, view_type, **options)
        return key + (
            self._must_hide_create(**options),
            self._can_manage_templates(),
            self.has_access("create"),
        )

    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type in ("form", "kanban", "list") and self._must_hide_create(
            **options
        ):
            arch.set("create", "0")
        if view_type in ("form", "kanban", "list") and not self.has_access("create"):
            # read-only users have the template group, which ``groups`` on the
            # buttons can't combine with the create right, so the buttons
            # creating agreements are removed here
            for node in arch.xpath(
                "//header/button[@name='create_new_agreement' or @name=$action]",
                action=str(self._get_create_from_template_action_id()),
            ):
                node.getparent().remove(node)
        if view_type == "form" and not self._can_manage_templates():
            for node in arch.xpath("//field[@name='is_template']"):
                node.set("readonly", "1")
        return arch, view

    def _get_new_agreement_default_vals(self):
        self.ensure_one()
        return {
            "name": self.env._("New"),
            # ``is_template`` is not copied, so ``create`` would otherwise fall
            # back on the ``default_is_template`` of the template action context
            "is_template": False,
            "template_id": self.id,
        }

    def action_view_agreement(self):
        self.ensure_one()
        return {
            "res_model": "agreement",
            "type": "ir.actions.act_window",
            "view_mode": "form",
            "res_id": self.id,
        }

    def create_new_agreement(self, vals=None):
        """Create a new agreement from this template and open it."""
        self.ensure_one()
        defaults = self._get_new_agreement_default_vals()
        defaults.update(vals or {})
        res = self.copy(defaults)
        return res.action_view_agreement()

    def recompute_from_template(self):
        """Replace the content copied from the template with a fresh copy.

        This module only records the reset in the chatter: the agreement
        header (partner, dates, code...) is never overwritten. Modules adding
        content to agreements (lines, sections, clauses...) extend this method
        to drop their records and copy them again from ``template_id``.
        """
        self.ensure_one()
        if self.template_id:
            self.message_post(
                body=self.env._(
                    "Agreement content reset from template %s",
                    self.template_id.display_name,
                )
            )
        return None

    def action_open_recompute_from_template_wizard(self):
        self.ensure_one()
        return {
            "name": self.env._("Recompute From Template"),
            "res_model": "recompute.agreement.from.template.wizard",
            "type": "ir.actions.act_window",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_agreement_id": self.id,
                "default_template_id": self.template_id.id,
            },
        }
