# Copyright 2021 Camptocamp (http://www.camptocamp.com).
# @author Iván Todorovich <ivan.todorovich@gmail.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from unittest.mock import patch

from odoo import fields
from odoo.tests import TransactionCase

from ..hooks import post_init_hook


class TestSubscriptionDate(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.mailing_list = cls.env["mailing.list"].create({"name": "Date test"})
        cls.mailing_contact = cls.env["mailing.contact"].create(
            {"name": "John Doe", "email": "john.doe@example.com"}
        )
        cls.subscriptions = cls.env["mailing.subscription"]
        cls.first_date = fields.Datetime.to_datetime("2021-01-02 03:04:05")
        cls.next_date = fields.Datetime.to_datetime("2022-02-03 04:05:06")

    def _create_subscription(self, **values):
        return self.subscriptions.create(
            dict(
                contact_id=self.mailing_contact.id,
                list_id=self.mailing_list.id,
                **values,
            )
        )

    def test_subscription_date(self):
        with patch.object(fields.Datetime, "now", return_value=self.first_date):
            subscription = self._create_subscription()
        self.assertEqual(subscription.subscription_date, self.first_date)
        subscription.opt_out = True
        self.assertFalse(subscription.subscription_date)
        with patch.object(fields.Datetime, "now", return_value=self.next_date):
            subscription.opt_out = False
        self.assertEqual(subscription.subscription_date, self.next_date)

    def test_subscription_date_opt_out(self):
        subscription = self._create_subscription(opt_out=True)
        self.assertFalse(subscription.subscription_date)
        with patch.object(fields.Datetime, "now", return_value=self.next_date):
            subscription.opt_out = False
        self.assertEqual(subscription.subscription_date, self.next_date)

    def test_repeated_opt_in_and_unrelated_write(self):
        with patch.object(fields.Datetime, "now", return_value=self.first_date):
            subscription = self._create_subscription()
        with patch.object(fields.Datetime, "now", return_value=self.next_date):
            subscription.write({"opt_out": False})
        self.assertEqual(subscription.subscription_date, self.next_date)
        subscription.write({"subscription_date": self.first_date})
        subscription.write({"contact_id": self.mailing_contact.id})
        subscription.flush_recordset(["subscription_date"])
        subscription.invalidate_recordset(["subscription_date"])
        self.assertEqual(subscription.subscription_date, self.first_date)

    def test_batch_create_overrides_supplied_dates(self):
        other_list = self.env["mailing.list"].create({"name": "Other date test"})
        with patch.object(fields.Datetime, "now", return_value=self.next_date):
            subscriptions = self.subscriptions.create(
                [
                    {
                        "contact_id": self.mailing_contact.id,
                        "list_id": mailing_list.id,
                        "opt_out": opt_out,
                        "subscription_date": self.first_date,
                    }
                    for mailing_list, opt_out in (
                        (self.mailing_list, False), (other_list, True)
                    )
                ]
            )
        self.assertEqual(subscriptions[0].subscription_date, self.next_date)
        self.assertFalse(subscriptions[1].subscription_date)
        subscriptions.write({"opt_out": True})
        self.assertFalse(any(subscriptions.mapped("subscription_date")))
        with patch.object(fields.Datetime, "now", return_value=self.first_date):
            subscriptions.write({"opt_out": False})
        self.assertEqual(
            subscriptions.mapped("subscription_date"), [self.first_date] * 2
        )

    def test_post_init_hook(self):
        active = self._create_subscription()
        other_list = self.env["mailing.list"].create({"name": "Opt-out hook test"})
        opted_out = self.subscriptions.create(
            {
                "contact_id": self.mailing_contact.id,
                "list_id": other_list.id,
                "opt_out": True,
            }
        )
        active.subscription_date = self.first_date
        self.subscriptions.flush_model()
        post_init_hook(self.env)
        (active | opted_out).invalidate_recordset(["subscription_date"])
        self.assertEqual(active.subscription_date, active.create_date)
        self.assertFalse(opted_out.subscription_date)
