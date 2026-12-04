import unittest
from dataclasses import replace

from m365_agent.pac import CAPABILITY, SandboxTarget, SolutionListContract


class PacContractTests(unittest.TestCase):
    def setUp(self):
        self.target = SandboxTarget("00000000-0000-0000-0000-000000000001",
                                    "00000000-0000-0000-0000-000000000002", "sandbox")
        self.contract = SolutionListContract(self.target)

    def test_only_fixed_read_command_is_generated(self):
        self.assertEqual(self.contract.arguments(CAPABILITY, self.target),
                         ("solution", "list", "--environment", self.target.environment_id, "--json"))
        for capability in ("solution delete", "pac.dataverse.solution_delete", ""):
            self.assertIsNone(self.contract.arguments(capability, self.target))

    def test_mismatch_and_unsafe_ids_are_denied(self):
        self.assertIsNone(self.contract.arguments(CAPABILITY, replace(self.target, environment_type="prod")))
        self.assertIsNone(self.contract.arguments(CAPABILITY, replace(self.target, tenant_id="other")))
        for target in (replace(self.target, environment_type="production"),
                       replace(self.target, environment_id="--help"),
                       replace(self.target, tenant_id="bad")):
            with self.subTest(target=target), self.assertRaises(ValueError):
                SolutionListContract(target)


if __name__ == "__main__":
    unittest.main()
