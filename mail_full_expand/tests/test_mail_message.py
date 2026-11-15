# Copyright 2014-2015 Grupo ESOC <http://www.grupoesoc.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from lxml import etree
from markupsafe import Markup

from odoo import Command, fields
from odoo.tests.common import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestMailMessage(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env,
            login="mail_full_expand_user",
            groups="base.group_user",
        )
        cls.document = cls.env["res.partner"].create({"name": "Full expand document"})
        cls.author = cls.env["res.partner"].create(
            {"name": "Full expand author", "email": "author@example.com"}
        )
        cls.attachment = cls.env["ir.attachment"].create(
            {
                "name": "full_expand.txt",
                "raw": b"Full expand attachment",
                "res_model": "res.partner",
                "res_id": cls.document.id,
            }
        )
        cls.date = fields.Datetime.to_datetime("2026-01-15 12:00:00")
        cls.message = cls.env["mail.message"].create(
            {
                "model": "res.partner",
                "res_id": cls.document.id,
                "message_type": "email",
                "subject": "Full expand subject",
                "author_id": cls.author.id,
                "email_from": "author@example.com",
                "date": cls.date,
                "partner_ids": [Command.link(cls.user.partner_id.id)],
                "attachment_ids": [Command.link(cls.attachment.id)],
                "body": Markup(
                    '<p>Visible body</p><blockquote data-o-mail-quote="1">'
                    'Quoted content</blockquote><div data-o-mail-quote="1">'
                    "Signature content</div>"
                ),
            }
        )
        cls.shown_fields = [
            "subject",
            "author_id",
            "email_from",
            "date",
            "partner_ids",
            "attachment_ids",
            "body",
        ]

    def test_action_and_view(self):
        view = self.env.ref("mail_full_expand.mail_message_view_form")
        action = self.env.ref("mail_full_expand.mail_message_action")
        self.assertEqual(view.model, "mail.message")
        self.assertEqual(view.type, "form")
        self.assertEqual(action.res_model, "mail.message")
        self.assertEqual(action.view_mode, "form")
        self.assertEqual(action.target, "new")
        self.assertEqual(action.view_id, view)

        result = (
            self.env["mail.message"]
            .with_user(self.user)
            .get_view(view_id=view.id, view_type="form")
        )
        arch = etree.fromstring(result["arch"])
        self.assertEqual(arch.tag, "form")
        for attribute in ("create", "edit", "delete", "duplicate"):
            self.assertEqual(arch.get(attribute), "0")
        for name in self.shown_fields:
            nodes = arch.xpath(".//field[@name=$name]", name=name)
            self.assertEqual(len(nodes), 1, name)
            self.assertEqual(nodes[0].get("readonly"), "1", name)
        self.assertEqual(arch.xpath(".//field[@name='body']/@widget"), ["html"])

    def test_open_message_as_internal_user(self):
        message = self.message.with_user(self.user)
        action = message.action_full_expand()
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "mail.message")
        self.assertEqual(action["target"], "new")
        self.assertEqual(action["res_id"], message.id)
        view_id = self.env.ref("mail_full_expand.mail_message_view_form").id
        self.assertEqual(action["views"], [(view_id, "form")])
        model = self.env[action["res_model"]].with_user(self.user)
        model.get_view(view_id=action["views"][0][0], view_type="form")
        values = model.browse(action["res_id"]).read(self.shown_fields)[0]
        self.assertEqual(values["subject"], "Full expand subject")
        self.assertEqual(values["author_id"][0], self.author.id)
        self.assertEqual(values["email_from"], "author@example.com")
        self.assertEqual(values["date"], self.date)
        self.assertEqual(values["partner_ids"], self.user.partner_id.ids)
        self.assertEqual(values["attachment_ids"], self.attachment.ids)
        self.assertIn("Visible body", values["body"])
        self.assertIn("Quoted content", values["body"])
        self.assertIn("Signature content", values["body"])
        self.assertEqual(values["body"], self.message.body)
        attachment = self.attachment.with_user(self.user).read(["name", "raw"])[0]
        self.assertEqual(attachment["name"], "full_expand.txt")
        self.assertEqual(attachment["raw"], b"Full expand attachment")
