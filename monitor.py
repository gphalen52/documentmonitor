"""A small change detector for public webpages and local files."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

STATE_FILE = Path(__file__).resolve().with_name("monitor_state.json")
MAX_BYTES = 5_000_000


def fetch_content(source):
    """Return the exact bytes of a webpage or local file."""
    if urlparse(source).scheme in ("http", "https"):
        request = Request(
            source,
            headers={"User-Agent": "DocumentMonitor/0.1 (learning project)"},
        )
        with urlopen(request, timeout=15) as response:
            content = response.read(MAX_BYTES + 1)
    else:
        with Path(source).open("rb") as file:
            content = file.read(MAX_BYTES + 1)

    if len(content) > MAX_BYTES:
        raise ValueError("Page or file exceeds the 5 MB limit.")
    return content


def fingerprint(content):
    """Produce a SHA-256 fingerprint of the content."""
    return hashlib.sha256(content).hexdigest()


def load_state(state_file):
    if not state_file.exists():
        return {}
    return json.loads(state_file.read_text(encoding="utf-8"))


def check_source(source, state_file=STATE_FILE):
    """Check for a change, save the latest fingerprint, and return a status."""
    source_id = (
        source if urlparse(source).scheme in ("http", "https")
        else str(Path(source).resolve())
    )
    state = load_state(state_file)
    content = fetch_content(source)
    current_hash = fingerprint(content)
    previous = state.get(source_id)

    if previous is None:
        status = "First check: baseline saved."
    elif previous["sha256"] == current_hash:
        status = "No change detected."
    else:
        status = "CHANGE DETECTED!"
        # Your challenge: save the changed content to a snapshot file here.

    state[source_id] = {
        "sha256": current_hash,
        "last_checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "size_bytes": len(content),
    }
    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="A public HTTP(S) URL or local file.")
    args = parser.parse_args()

    try:
        status = check_source(args.source)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not check source: {error}\n")

    print(status)
    print(f"State saved to {STATE_FILE.name}")


if __name__ == "__main__":
    main()
