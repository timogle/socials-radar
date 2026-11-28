import re
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class InstallationKitTests(unittest.TestCase):
    def test_example_config_requires_setup_before_external_work(self):
        with (ROOT / "config.example.toml").open("rb") as config_file:
            config = tomllib.load(config_file)
        self.assertEqual(set(config["delivery"]), {"telegram"})
        telegram = config["delivery"]["telegram"]
        self.assertFalse(telegram["enabled"])
        template = (ROOT / telegram["start_message_file"]).read_text().strip()
        self.assertTrue(0 < len(template) <= 4096)
        self.assertFalse(config["schedule"]["enabled"])
        self.assertFalse(config["sources"]["reddit"]["enabled"])

    def test_installation_docs_link_to_existing_files(self):
        docs = [ROOT / "README.md", ROOT / "PROMPT.md", *(ROOT / "docs").glob("*.md")]
        for doc in docs:
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if link.startswith(("https://", "#")):
                    continue
                with self.subTest(doc=doc.name, link=link):
                    self.assertTrue((doc.parent / link.split("#")[0]).is_file())
