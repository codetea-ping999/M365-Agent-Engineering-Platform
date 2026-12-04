import json
import unittest
from unittest.mock import patch

from m365_agent.__main__ import main
from m365_agent.doctor import diagnose


class DoctorTests(unittest.TestCase):
    def test_found_pac_is_unverified_and_path_is_not_disclosed(self):
        with patch("m365_agent.doctor.shutil.which", return_value="/private/canary/pac"):
            result = diagnose()
        self.assertEqual(result["status"], "not_ready")
        self.assertIn({"id": "pac_cli", "status": "detected_unverified"}, result["checks"])
        self.assertNotIn("canary", json.dumps(result))

    def test_missing_pac_and_live_adapters_are_reported(self):
        with patch("m365_agent.doctor.shutil.which", return_value=None):
            checks = {check["id"]: check["status"] for check in diagnose()["checks"]}
        self.assertEqual(checks["pac_cli"], "not_found")
        self.assertEqual(checks["graph_live_adapter"], "not_implemented")
        self.assertEqual(checks["tenant_authorization"], "not_checked")

    def test_cli_doctor_is_offline_and_reports_not_ready(self):
        with patch("sys.argv", ["m365_agent", "doctor"]), \
             patch("m365_agent.doctor.shutil.which", return_value=None), \
             patch("builtins.print") as output:
            self.assertEqual(main(), 2)
        self.assertEqual(json.loads(output.call_args.args[0])["mode"], "offline")


if __name__ == "__main__":
    unittest.main()
