# Copyright 2021 Camptocamp (http://www.camptocamp.com).
# @author Iván Todorovich <ivan.todorovich@gmail.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


def post_init_hook(env):
    env.cr.execute(
        """
        UPDATE mailing_subscription
        SET subscription_date = create_date
        WHERE NOT opt_out
        """
    )
