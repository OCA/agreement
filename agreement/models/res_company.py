# Copyright 2026 Christopher Rogos
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    agreement_sequence_id = fields.Many2one(
        "ir.sequence",
        string="Agreement Code Sequence",
        domain="[('code', '=', 'agreement')]",
        check_company=True,
        help="If set, the code of new agreements is taken from this sequence "
        "and cannot be entered manually.",
    )
