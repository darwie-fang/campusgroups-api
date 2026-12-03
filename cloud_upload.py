"""Upload your CampusGroups session to the cloud relay, so Claude on the web can use it
without you attaching or pasting anything.

setup.sh runs this automatically after you log in, when ~/.gsb-api/cloud.json exists.
It sends only the session (the same cookies gsb.py login already saved) — never your
password — and prints no cookie values.

Set it up once (the URL and key are given to you by Claude):
    python3 cloud_upload.py --configure <RELAY_URL> <UPLOAD_KEY>
Then every `setup.sh` run uploads your fresh login on its own.
"""
import json
import sys
import urllib.request
from pathlib import Path

DIR = Path.home() / ".gsb-api"
SESSION = DIR / "session.json"
CONFIG = DIR / "cloud.json"


def configure(url: str, key: str) -> None:
    DIR.mkdir(mode=0o700, exist_ok=True)
    CONFIG.write_text(json.dumps({"url": url, "key": key}))
    CONFIG.chmod(0o600)
    print("Saved cloud upload settings. Future logins will upload automatically.")


def upload() -> int:
    if not CONFIG.exists():
        return 0  # not set up for the cloud relay; nothing to do (desktop-only users)
    cfg = json.loads(CONFIG.read_text())
    if not SESSION.exists():
        print("No saved session. Run: python3 gsb.py login")
        return 1
    state = json.loads(SESSION.read_text())
    body = json.dumps({"storage_state": state}).encode()
    req = urllib.request.Request(
        cfg["url"], data=body, method="POST",
        headers={"Content-Type": "application/json", "x-upload-key": cfg["key"]})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"Uploaded your CampusGroups login to the cloud ({r.status}). "
                  "Claude on the web will keep it fresh from here.")
        return 0
    except Exception as e:  # network, auth, or the relay being asleep
        print(f"Couldn't upload to the cloud right now: {e}")
        return 1


def main(argv) -> int:
    if argv and argv[0] == "--configure":
        if len(argv) < 3:
            print("usage: python3 cloud_upload.py --configure <RELAY_URL> <UPLOAD_KEY>")
            return 2
        configure(argv[1], argv[2])
        return 0
    return upload()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
