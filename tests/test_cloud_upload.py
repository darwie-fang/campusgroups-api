"""cloud_upload configure writes settings; upload is a no-op when not set up. No network."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import cloud_upload as cu


class TestCloudUpload(unittest.TestCase):
    def setUp(self):
        self._d = TemporaryDirectory()
        self._dir, self._cfg, self._sess = cu.DIR, cu.CONFIG, cu.SESSION
        cu.DIR = Path(self._d.name)
        cu.CONFIG = cu.DIR / "cloud.json"
        cu.SESSION = cu.DIR / "session.json"

    def tearDown(self):
        cu.DIR, cu.CONFIG, cu.SESSION = self._dir, self._cfg, self._sess
        self._d.cleanup()

    def test_configure_writes_url_and_key(self):
        cu.configure("https://x.functions.supabase.co/cg-session", "KEY123")
        saved = json.loads(cu.CONFIG.read_text())
        self.assertEqual(saved, {"url": "https://x.functions.supabase.co/cg-session", "key": "KEY123"})

    def test_upload_noop_without_config(self):
        self.assertEqual(cu.upload(), 0)   # desktop-only user: silently does nothing

    def test_main_configure_dispatch(self):
        self.assertEqual(cu.main(["--configure", "https://u", "k"]), 0)
        self.assertTrue(cu.CONFIG.exists())


if __name__ == "__main__":
    unittest.main()
