# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import json
import uuid

from odoo.tests.common import HttpCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestFullExpandRpc(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.password = uuid.uuid4().hex
        cls.user = new_test_user(
            cls.env,
            login="full_expand_rpc",
            password=cls.password,
            groups="base.group_user",
        )
        cls.portal = new_test_user(
            cls.env,
            login="full_expand_rpc_portal",
            password=cls.password,
            groups="base.group_portal",
        )
        cls.document = cls.env["res.partner"].create({"name": "Document RPC"})
        cls.message = cls.env["mail.message"].create(
            {
                "model": "res.partner",
                "res_id": cls.document.id,
                "message_type": "comment",
                "subtype_id": cls.env.ref("mail.mt_note").id,
                "subject": "Sujet RPC",
                "body": "<p>Corps RPC</p>",
                "author_id": cls.user.partner_id.id,
            }
        )

    def _rpc(self, method, args, kwargs=None):
        response = self.url_open(
            f"/web/dataset/call_kw/mail.message/{method}",
            data=json.dumps(
                {
                    "jsonrpc": "2.0",
                    "method": "call",
                    "params": {
                        "model": "mail.message",
                        "method": method,
                        "args": args,
                        "kwargs": kwargs or {},
                    },
                }
            ),
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
        return response.json()

    def test_full_expand_rpc(self):
        self.authenticate(self.user.login, self.password)
        response = self._rpc("action_full_expand", [[self.message.id]])
        self.assertNotIn("error", response)
        action = response["result"]
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "mail.message")
        self.assertEqual(action["res_id"], self.message.id)
        self.assertEqual(action["target"], "new")
        view_id = self.env.ref("mail_full_expand.mail_message_view_form").id
        self.assertIn([view_id, "form"], action["views"])
        response = self._rpc("get_views", [[[view_id, "form"]]], {"options": {}})
        self.assertNotIn("error", response)
        self.assertIn("form", response["result"]["views"])
        response = self._rpc(
            "web_read",
            [[self.message.id]],
            {"specification": {"subject": {}, "body": {}, "email_from": {}}},
        )
        self.assertNotIn("error", response)
        values = response["result"][0]
        self.assertEqual(values["subject"], self.message.subject)
        self.assertEqual(values["body"], self.message.body)

    def test_full_expand_rpc_refused(self):
        self.authenticate(self.portal.login, self.password)
        response = self._rpc("action_full_expand", [[self.message.id]])
        self.assertIn("error", response)
        self.assertNotIn("result", response)
