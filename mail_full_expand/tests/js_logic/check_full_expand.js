// License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

async function main() {
    const entries = [];
    const calls = [];
    const action = {type: "ir.actions.act_window"};
    const component = {
        store: {self: {isInternalUser: true}},
        props: {message: {persistent: true, id: 42}},
    };
    const services = {
        orm: {call: async (...args) => {
            calls.push(["orm", ...args]);
            return action;
        }},
        action: {doAction: (value) => calls.push(["action", value])},
    };
    const source = fs.readFileSync(path.resolve(
        __dirname, "../../static/src/components/message/mail_full_expand.js"
    ), "utf8").replace(/^\s*import\s[^;]*;\s*$/gm, "");
    vm.runInNewContext(source, {
        Component: class {},
        useComponent: () => component,
        messageActionsRegistry: {add: (key, definition) => entries.push([key, definition])},
        _t: (value) => value,
        useService: (name) => {
            assert.ok(Object.hasOwn(services, name), "Service inconnu");
            return services[name];
        },
    });
    assert.equal(entries.length, 1);
    assert.equal(entries[0][0], "full-expand");
    const definition = entries[0][1];
    for (const field of ["icon", "title"]) {
        assert.equal(typeof definition[field], "string", field);
        assert.ok(definition[field].length, field);
    }
    assert.equal(typeof definition.sequence, "number");
    for (const field of ["callComponent", "onClick", "props", "setup", "condition"]) {
        assert.equal(typeof definition[field], "function", field);
    }
    console.log("OK registre");
    assert.equal(definition.condition(component), true);
    component.store.self.isInternalUser = false;
    assert.equal(definition.condition(component), false);
    component.store.self.isInternalUser = true;
    component.props.message.persistent = false;
    assert.equal(definition.condition(component), false);
    component.props.message.persistent = true;
    console.log("OK condition");
    definition.setup();
    async function verify(callback, label) {
        calls.length = 0;
        await callback();
        // Normalisation des tableaux provenant du contexte vm.
        assert.deepEqual(JSON.parse(JSON.stringify(calls)), [
            ["orm", "mail.message", "action_full_expand", [[42]]],
            ["action", action],
        ]);
        assert.equal(calls[1][1], action);
        console.log(`OK ${label}`);
    }
    await verify(() => definition.onClick(component), "onClick");
    await verify(() => definition.props(component).onClick(), "props");
}

main().catch((error) => {
    console.error(`ECHEC ${error.message}`);
    process.exitCode = 1;
});
