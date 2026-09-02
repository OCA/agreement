# Copyright 2026 glueckkanja AG (https://www.glueckkanja.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, new_test_user, users


class TestAgreementTemplate(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.user_no_template_group = new_test_user(
            cls.env,
            login="user_no_template_group",
            groups="base.group_user,agreement.group_agreement_user",
        )
        cls.agreement_user = new_test_user(
            cls.env,
            login="agreement_user",
            groups="base.group_user,agreement.group_agreement_user",
        )
        cls.agreement_manager = new_test_user(
            cls.env,
            login="agreement_manager",
            groups="base.group_user,agreement.group_agreement_manager",
        )
        cls.test_customer = cls.env["res.partner"].create({"name": "TestCustomer"})
        cls.test_agreement = cls.env["agreement"].create(
            {
                "name": "TestAgreement",
                "code": "TA001",
                "partner_id": cls.test_customer.id,
                "start_date": fields.Date.today(),
                "end_date": fields.Date.today() + timedelta(days=365),
            }
        )

    def test_recompute_logic(self):
        template = self.env["agreement"].create(
            {
                "name": "Template Agreement",
                "code": "TA001",
                "is_template": True,
            }
        )
        self.test_agreement.template_id = template.id
        message_count = len(self.test_agreement.message_ids)

        self.test_agreement.recompute_from_template()

        self.assertEqual(len(self.test_agreement.message_ids), message_count + 1)
        # the agreement header is never taken over from the template
        self.assertEqual(self.test_agreement.name, "TestAgreement")
        self.assertEqual(self.test_agreement.partner_id, self.test_customer)

    def test_create_new_agreement(self):
        action = self.test_agreement.create_new_agreement()

        self.assertEqual(action["res_model"], "agreement")
        self.assertNotIn("view_type", action)
        new_agreement = self.env["agreement"].browse(action["res_id"])
        self.assertTrue(new_agreement.exists())
        self.assertNotEqual(new_agreement, self.test_agreement)
        self.assertEqual(new_agreement.name, "New")
        self.assertEqual(new_agreement.template_id, self.test_agreement)

    def test_create_new_agreement_from_wizard(self):
        template = self.env["agreement"].create(
            {"name": "Template Agreement", "code": "TA003", "is_template": True}
        )
        wizard = self.env["create.agreement.wizard"].create(
            {"template_id": template.id, "name": "From Wizard"}
        )

        action = wizard.with_user(self.agreement_user).create_agreement()

        new_agreement = self.env["agreement"].browse(action["res_id"])
        self.assertEqual(new_agreement.name, "From Wizard")
        self.assertEqual(new_agreement.template_id, template)
        self.assertFalse(new_agreement.is_template)

    def test_create_new_agreement_needs_one_template(self):
        templates = self.env["agreement"].create(
            [
                {"name": "Template 1", "code": "TA004", "is_template": True},
                {"name": "Template 2", "code": "TA005", "is_template": True},
            ]
        )
        with self.assertRaises(ValueError):
            templates.create_new_agreement()

    def test_create_new_agreement_is_not_a_template(self):
        template = self.env["agreement"].create(
            {
                "name": "Template Agreement",
                "code": "TA002",
                "is_template": True,
            }
        )

        # the button is pressed from the template action, whose context makes
        # every new record a template by default
        template.with_context(default_is_template=True).create_new_agreement()

        new_agreement = self.env["agreement"].search(
            [("template_id", "=", template.id)]
        )
        self.assertEqual(len(new_agreement), 1)
        self.assertFalse(new_agreement.is_template)

    def test_action_open_recompute_from_template_wizard(self):
        template = self.env["agreement"].create(
            {
                "name": "Template Agreement",
                "code": "TA001",
                "is_template": True,
            }
        )
        self.test_agreement.template_id = template

        action = self.test_agreement.action_open_recompute_from_template_wizard()

        self.assertEqual(
            action["res_model"], "recompute.agreement.from.template.wizard"
        )
        self.assertEqual(action["target"], "new")
        self.assertEqual(
            action["context"]["default_agreement_id"],
            self.test_agreement.id,
        )

    def test_create_hidden_only_for_template_users(self):
        agreement = self.env["agreement"]
        self.assertEqual(
            agreement.get_view(view_type="list")["arch"].count('create="0"'), 1
        )
        self.assertNotIn(
            'create="0"',
            agreement.with_context(default_is_template=True).get_view(view_type="list")[
                "arch"
            ],
        )

    def test_create_visible_on_template_action(self):
        # the client strips the action context before calling get_views, only
        # the action id tells the template views apart from the agreement ones
        agreement = self.env["agreement"]
        template_action = self.env.ref("agreement.agreement_template_action")
        for view_type in ("list", "kanban", "form"):
            with self.subTest(view_type=view_type):
                self.assertIn(
                    'create="0"',
                    agreement.get_view(
                        view_type=view_type,
                        action_id=self.env.ref("agreement.agreement_action").id,
                    )["arch"],
                )
                self.assertNotIn(
                    'create="0"',
                    agreement.get_view(
                        view_type=view_type, action_id=template_action.id
                    )["arch"],
                )

    def test_template_create_only_for_managers(self):
        template_action_id = self.env.ref("agreement.agreement_template_action").id
        agreement_user = self.agreement_user
        agreement_manager = self.agreement_manager

        def template_arch(user, view_type):
            return (
                self.env["agreement"]
                .with_user(user)
                .get_view(view_type=view_type, action_id=template_action_id)["arch"]
            )

        for view_type in ("list", "kanban", "form"):
            with self.subTest(view_type=view_type):
                self.assertIn('create="0"', template_arch(agreement_user, view_type))
                self.assertNotIn(
                    'create="0"', template_arch(agreement_manager, view_type)
                )

    @users("user_no_template_group")
    def test_create_visible_without_template_group(self):
        # the agreement groups imply the template group, so the implication has
        # to be dropped to get a user without it
        self.env.ref(
            "agreement.group_agreement_readonly"
        ).sudo().implied_ids -= self.env.ref("agreement.group_use_agreement_template")
        agreement = self.env["agreement"]
        self.assertNotIn('create="0"', agreement.get_view(view_type="list")["arch"])

    def test_template_access_enforced_on_server(self):
        agreement_as_user = self.env["agreement"].with_user(self.agreement_user)
        with self.assertRaises(AccessError):
            agreement_as_user.create(
                {"name": "User Template", "code": "TA010", "is_template": True}
            )
        with self.assertRaises(AccessError):
            agreement_as_user.with_context(default_is_template=True).create(
                {"name": "User Template", "code": "TA011"}
            )
        with self.assertRaises(AccessError):
            self.test_agreement.with_user(self.agreement_user).write(
                {"is_template": True}
            )
        # regular agreements stay writable for users
        self.test_agreement.with_user(self.agreement_user).write({"name": "Renamed"})
        self.assertEqual(self.test_agreement.name, "Renamed")
        # managers manage templates
        template = (
            self.env["agreement"]
            .with_user(self.agreement_manager)
            .create({"name": "Manager Template", "code": "TA012", "is_template": True})
        )
        self.assertTrue(template.is_template)

    def test_is_template_readonly_for_users(self):
        def is_template_node(user):
            arch = (
                self.env["agreement"].with_user(user).get_view(view_type="form")["arch"]
            )
            return arch[arch.index('name="is_template"') :].split(">", 1)[0]

        self.assertIn('readonly="1"', is_template_node(self.agreement_user))
        self.assertNotIn('readonly="1"', is_template_node(self.agreement_manager))

    def test_template_buttons_hidden_for_readonly_users(self):
        readonly_user = new_test_user(
            self.env,
            login="agreement_readonly",
            groups="base.group_user,agreement.group_agreement_readonly",
        )
        wizard_action = str(
            self.env.ref("agreement_template.create_agreement_from_template_action").id
        )
        agreement = self.env["agreement"]
        for view_type in ("list", "kanban", "form"):
            with self.subTest(view_type=view_type):
                readonly_arch = agreement.with_user(readonly_user).get_view(
                    view_type=view_type
                )["arch"]
                user_arch = agreement.with_user(self.agreement_user).get_view(
                    view_type=view_type
                )["arch"]
                self.assertNotIn(f'name="{wizard_action}"', readonly_arch)
                self.assertIn(f'name="{wizard_action}"', user_arch)
        for button in (
            "create_new_agreement",
            "action_open_recompute_from_template_wizard",
        ):
            with self.subTest(button=button):
                self.assertNotIn(
                    f'name="{button}"',
                    agreement.with_user(readonly_user).get_view(view_type="form")[
                        "arch"
                    ],
                )
                self.assertIn(
                    f'name="{button}"',
                    agreement.with_user(self.agreement_user).get_view(view_type="form")[
                        "arch"
                    ],
                )
