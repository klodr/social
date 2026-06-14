# Copyright 2026 Altixia (https://altixia.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo.tests.common import TransactionCase


class TestMailShowFollower(TransactionCase):
    def test_show_in_cc_default(self):
        user = self.env["res.users"].create(
            {"name": "CC User", "login": "cc_user_test"}
        )
        self.assertTrue(user.show_in_cc)

    def test_build_cc_text_empty(self):
        empty = self.env["res.partner"].browse()
        self.assertEqual(self.env["mail.mail"]._build_cc_text(empty), "")

    def test_build_cc_text_contains_partner_name(self):
        partner = self.env["res.partner"].create(
            {"name": "Alice CC", "email": "alice@example.com"}
        )
        text = self.env["mail.mail"]._build_cc_text(partner)
        self.assertIn("Alice CC", text)
