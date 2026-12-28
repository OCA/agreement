# Copyright 2021 Ecosoft Co., Ltd (http://ecosoft.co.th)
# Copyright 2021 Sergio Teruel - Tecnativa
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)

from odoo.tests import Form
from odoo.tests.common import TransactionCase


class TestAgreement(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.agreement_type = cls.env["agreement.type"].create(
            {
                "name": "Test Agreement Type",
                "domain": "purchase",
            }
        )
        cls.agreement = cls.env["agreement"].create(
            {
                "code": "TEST-AGREEMENT",
                "name": "Test agreement",
            }
        )

    def test_domain_selection(self):
        domain_agreement_type = self.env["agreement.type"]._domain_selection()
        domain_agreement = self.env["agreement"]._domain_selection()
        self.assertEqual(domain_agreement_type, domain_agreement)

    def test_agreement_type_change(self):
        self.agreement.write({"agreement_type_id": self.agreement_type.id})
        self.assertEqual(self.agreement.domain, self.agreement_type.domain)

    def test_user_id_defaults_to_current_user(self):
        self.assertEqual(self.agreement.user_id, self.env.user)
        other = self.env["res.users"].create({"name": "Other", "login": "other_user"})
        self.agreement.user_id = other
        self.assertEqual(self.agreement.user_id, other)

    def test_compute_display_name(self):
        display_name = self.agreement.display_name
        self.assertEqual(display_name, f"[{self.agreement.code}] {self.agreement.name}")

    def test_copy(self):
        agreement1 = self.agreement.copy(default={"code": "Test Code"})
        agreement2 = self.agreement.copy()
        self.assertEqual(agreement1.code, "Test Code")
        self.assertEqual(agreement2.code, f"{self.agreement.code} (copy)")

    def test_code_manual(self):
        """Without a sequence on the company the code is entered by the user."""
        self.assertFalse(self.agreement.is_code_automatic)
        form = Form(self.env["agreement"])
        form.name = "Manual"
        form.code = "MANUAL"
        form.partner_id = self.env.company.partner_id
        self.assertEqual(form.save().code, "MANUAL")

    def test_code_sequence(self):
        """With a sequence on the company the code is always set on create."""
        self.env.company.agreement_sequence_id = self.env["ir.sequence"].create(
            {"name": "Agreement", "code": "agreement", "prefix": "AGR-", "padding": 3}
        )
        # a discarded form does not use up a number
        form = Form(self.env["agreement"])
        self.assertTrue(form._get_modifier("code", "readonly"))
        self.assertFalse(form._get_modifier("code", "required"))
        form = Form(self.env["agreement"])
        form.name = "Automatic"
        form.partner_id = self.env.company.partner_id
        agreement = form.save()
        self.assertEqual(agreement.code, "AGR-001")
        self.assertEqual(agreement.copy().code, "AGR-002")
        # a code given explicitly is kept and does not use up a number
        agreement = self.env["agreement"].create({"name": "Given", "code": "GIVEN"})
        self.assertEqual(agreement.code, "GIVEN")
        agreement = self.env["agreement"].create({"name": "Not given"})
        self.assertEqual(agreement.code, "AGR-003")
        # the numbering of the selected company applies, not the user's
        company = self.env["res.company"].create({"name": "Manual codes"})
        form = Form(self.env["agreement"])
        form.company_id = company
        self.assertFalse(form._get_modifier("code", "readonly"))
        self.assertTrue(form._get_modifier("code", "required"))
        form.name = "Other company"
        form.code = "OTHER"
        form.partner_id = company.partner_id
        self.assertEqual(form.save().code, "OTHER")
