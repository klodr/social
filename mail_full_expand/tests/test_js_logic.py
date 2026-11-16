# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import shutil
import subprocess
from pathlib import Path

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFullExpandJsLogic(TransactionCase):
    def test_full_expand_js_logic(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("node absent")
        script = Path(__file__).parent / "js_logic" / "check_full_expand.js"
        result = subprocess.run(
            [node, str(script)],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("ECHEC", result.stdout + result.stderr)
        for label in ("registre", "condition", "onClick", "props"):
            self.assertIn(f"OK {label}\n", result.stdout)
