"""Static validation only; does not install packages or touch an Ubuntu host."""
import configparser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class HardeningAssetTests(unittest.TestCase):
    def test_fail2ban_jail_parses(self):
        path = ROOT / "fail2ban/jail.d/sshd-lab.local"
        parser = configparser.ConfigParser(interpolation=None)
        self.assertEqual(parser.read(path), [str(path)])
        self.assertIn("sshd", parser)
        jail = parser["sshd"]
        self.assertEqual(jail["enabled"], "true")
        self.assertEqual(jail["backend"], "systemd")
        self.assertEqual(int(jail["maxretry"]), 5)
        self.assertEqual(jail["findtime"], "10m")
        self.assertEqual(jail["bantime"], "15m")

    def test_audit_rules_are_non_mutating_and_limited(self):
        lines = (ROOT / "auditd/60-lab-monitor.rules").read_text().splitlines()
        active = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
        self.assertGreaterEqual(len(active), 6)
        for line in active:
            self.assertRegex(line, r"^-w /etc/[^ ]+ -p wa -k lab_[a-z_]+$")
            self.assertNotIn(" -e 2", line)
        self.assertEqual(len(active), len(set(active)))

    def test_comparison_has_blank_result_sections(self):
        content = (ROOT / "evidence/before-after.md").read_text()
        self.assertIn("## Before\n\n## Changes", content)
        self.assertIn("## After\n\n## What I learned", content)

    def test_collector_requires_private_destination(self):
        script = (ROOT / "scripts/collect-baseline.sh").read_text()
        self.assertIn("umask 077", script)
        self.assertIn("before|after", script)
        self.assertNotIn("usg fix", script)
        self.assertNotIn("lynis --upload", script)

if __name__ == "__main__":
    unittest.main()
