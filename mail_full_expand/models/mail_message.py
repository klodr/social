# Copyright 2014-2015 Grupo ESOC <http://www.grupoesoc.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import models


class MailMessage(models.Model):
    _inherit = "mail.message"

    def action_full_expand(self):
        self.ensure_one()
        self.check_access("read")
        action = self.env["ir.actions.actions"]._for_xml_id(
            "mail_full_expand.mail_message_action"
        )
        action["res_id"] = self.id
        return action
