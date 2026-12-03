"""Static documentation consistency checks; no pfSense device is contacted."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class LabDocumentationTests(unittest.TestCase):
    def test_network_plan_contains_four_separate_vlans(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for vlan in (10, 20, 30, 40):
            self.assertIn(f"| {vlan} |", readme)
            self.assertIn(f"10.77.{vlan}.0/24", readme)
            self.assertIn(f"10.77.{vlan}.1", readme)

    def test_policy_has_default_deny_and_explicit_jellyfin_service(self):
        policy = (ROOT / "firewall-policy.md").read_text(encoding="utf-8")
        for term in ("Default block", "JELLYFIN_HOST", "8096", "Block + log", "anti-lockout", "IPv6"):
            self.assertIn(term, policy)

    def test_validation_plan_lists_all_checks(self):
        validation = (ROOT / "validation.md").read_text(encoding="utf-8")
        ids = re.findall(r"\| (V\d\d) \|", validation)
        self.assertEqual(ids, [f"V{i:02}" for i in range(1, 13)])
        self.assertIn("## Findings\n\n## What I learned", validation)

if __name__ == "__main__":
    unittest.main()
