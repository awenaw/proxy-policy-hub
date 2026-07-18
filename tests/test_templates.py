import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MIHOMO_TEMPLATE = ROOT / "templates" / "mihomo.example.yaml"


class TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = MIHOMO_TEMPLATE.read_text()

    def test_public_template_contains_no_real_substore_host(self):
        hosts = re.findall(r"https://([^/]+)/share/col/", self.content)
        self.assertEqual(hosts, ["substore.example.com"])
        self.assertIn("token=SUB_STORE_TOKEN", self.content)

    def test_substore_provider_requests_mihomo_yaml(self):
        self.assertIn("User-Agent:\n        - clash.meta", self.content)

    def test_every_category_is_mapped(self):
        mappings = {
            "reject": "广告拦截",
            "ai": "AI",
            "developer": "开发服务",
            "streaming": "流媒体",
            "direct": "DIRECT",
            "proxy": "节点选择",
        }
        for category, policy in mappings.items():
            with self.subTest(category=category):
                self.assertIn(f"dist/mihomo/{category}.yaml", self.content)
                self.assertIn(f"RULE-SET,{category},{policy}", self.content)


if __name__ == "__main__":
    unittest.main()
