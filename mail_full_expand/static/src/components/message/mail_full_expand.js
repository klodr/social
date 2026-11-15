/** @odoo-module **/

/* Copyright 2014-2015 Grupo ESOC <http://www.grupoesoc.es>
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
 */
import {Component, useComponent} from "@odoo/owl";
import {messageActionsRegistry} from "@mail/core/common/message_actions";
import {_t} from "@web/core/l10n/translation";
import {useService} from "@web/core/utils/hooks";

class FullExpandButton extends Component {
    static template = "mail_full_expand.FullExpandButton";
    static props = {
        onClick: Function,
        title: String,
        classNames: {type: Object, optional: true},
    };
}

async function expandMessage(component) {
    const action = await component.fullExpandOrm.call(
        "mail.message",
        "action_full_expand",
        [[component.props.message.id]]
    );
    return component.fullExpandAction.doAction(action);
}

messageActionsRegistry.add("full-expand", {
    condition: (component) =>
        component.store.self.isInternalUser && component.props.message.persistent,
    icon: "fa fa-expand",
    title: _t("Expand"),
    sequence: 25,
    onClick: expandMessage,
    callComponent: FullExpandButton,
    props: (component) => ({
        onClick: () => expandMessage(component),
        title: _t("Expand"),
    }),
    setup() {
        const component = useComponent();
        component.fullExpandAction = useService("action");
        component.fullExpandOrm = useService("orm");
    },
});
