import importlib.util
import ipaddress
import unittest
from pathlib import Path


BUILD_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build.py"
SPEC = importlib.util.spec_from_file_location("rule_build", BUILD_PATH)
assert SPEC and SPEC.loader
BUILD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILD)


class BuildTests(unittest.TestCase):
    def test_quantumult_x_type_mapping(self):
        output = BUILD.render_plain(
            "sample",
            [("DOMAIN-SUFFIX", "example.com"), ("IP-CIDR6", "2001:db8::/32")],
            "quantumult-x",
        )
        self.assertIn("HOST-SUFFIX,example.com", output)
        self.assertIn("IP6-CIDR,2001:db8::/32", output)

    def test_mihomo_payload(self):
        output = BUILD.render_mihomo("sample", [("DOMAIN", "api.example.com")])
        self.assertIn("payload:\n  - DOMAIN,api.example.com\n", output)

    def test_empty_mihomo_payload_is_a_list(self):
        output = BUILD.render_mihomo("sample", [])
        self.assertIn("payload: []\n", output)

    def test_network_is_normalized(self):
        kind, value = BUILD.parse_rule(
            "IP-CIDR,192.0.2.9/24", Path("sample.list"), 1
        )
        self.assertEqual(kind, "IP-CIDR")
        self.assertEqual(ipaddress.ip_network(value), ipaddress.ip_network("192.0.2.0/24"))

    def test_invalid_domain_is_rejected(self):
        with self.assertRaises(BUILD.RuleError):
            BUILD.parse_rule("DOMAIN-SUFFIX,bad_domain", Path("sample.list"), 1)


if __name__ == "__main__":
    unittest.main()
