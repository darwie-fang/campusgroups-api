"""Rotated cookies are saved back, so the login survives a restart (the fast-logout bug)."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import gsb_client as g


class TestSessionPersist(unittest.TestCase):
    def setUp(self):
        self._dir = TemporaryDirectory()
        self._sd, self._sf = g.SESSION_DIR, g.SESSION_FILE
        g.SESSION_DIR = Path(self._dir.name)
        g.SESSION_FILE = g.SESSION_DIR / "session.json"
        g.SESSION_FILE.write_text(json.dumps({"cookies": [
            {"name": "sess", "value": "old", "domain": "groups.gsb.columbia.edu", "path": "/"}]}))

    def tearDown(self):
        g.SESSION_DIR, g.SESSION_FILE = self._sd, self._sf
        self._dir.cleanup()

    def _cookies_on_disk(self):
        return {c["name"]: c["value"] for c in json.loads(g.SESSION_FILE.read_text())["cookies"]}

    def test_rotated_cookies_are_written_back(self):
        c = g.GSBClient()
        s = c._session()                       # loads "old"
        s.cookies.set("sess", "rotated", domain="groups.gsb.columbia.edu", path="/")
        s.cookies.set("AWSALB", "new7day", domain="groups.gsb.columbia.edu", path="/")
        c._persist()
        self.assertEqual(self._cookies_on_disk(), {"sess": "rotated", "AWSALB": "new7day"})

    def test_a_fresh_client_reloads_the_rotated_cookies(self):
        """The restart case: a new process must pick up the rotated login, not the old one."""
        c = g.GSBClient()
        s = c._session()
        s.cookies.set("sess", "rotated", domain="groups.gsb.columbia.edu", path="/")
        c._persist()
        fresh = g.GSBClient()                   # simulates a restart
        reloaded = fresh._session()
        self.assertEqual(reloaded.cookies.get("sess", domain="groups.gsb.columbia.edu"), "rotated")

    def test_persist_is_noop_before_any_request(self):
        before = g.SESSION_FILE.read_text()
        g.GSBClient()._persist()                # _s is None
        self.assertEqual(g.SESSION_FILE.read_text(), before)


if __name__ == "__main__":
    unittest.main()
