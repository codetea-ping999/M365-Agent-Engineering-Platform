import unittest

from m365_agent.core import execute


class PolicyTests(unittest.TestCase):
    def test_inventory(self):
        for product in ("power-apps", "power-automate", "sharepoint"):
            with self.subTest(product=product):
                result = execute("inventory", product)
                self.assertEqual(result["status"], "ok")
                self.assertEqual(result["data"][0]["source"], "mock")
                self.assertEqual(result["audit"]["decision"], "allow")

    def test_writes_denied(self):
        for operation in ("create", "update", "delete", "deploy"):
            self.assertEqual(execute(operation, "sharepoint")["status"], "denied")

    def test_unknown_product(self):
        self.assertEqual(execute("inventory", "unknown")["status"], "denied")

    def test_real_environment_denied(self):
        for environment in ("dev", "prod", "tenant-id", ""):
            result = execute("inventory", "sharepoint", environment)
            self.assertEqual(result["status"], "denied")
            self.assertNotIn("data", result)

    def test_audit_does_not_echo_untrusted_input(self):
        result = execute("secret-value", "secret-value", "secret-value")
        self.assertNotIn("secret-value", str(result))
        self.assertEqual(result["audit"]["decision"], "deny")


if __name__ == "__main__":
    unittest.main()
