"""A small change detector for public webpages and local files."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

STATE_FILE = Path(__file__).resolve().with_name("monitor_state.json")
SNAPSHOT_DIR = Path(__file__).resolve().with_name("snapshots")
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


def write_atomic(path, data):
    """Write bytes to a temp file, then rename, so a crash can't leave a partial file."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def save_snapshot(source_id, content, current_hash, snapshot_dir=SNAPSHOT_DIR):
    """Save content under snapshots/<source-hash>/<timestamp>_<content-hash>.bin"""
    # The source ID (URL or path) isn't safe as a filename, so hash it.
    source_key = hashlib.sha256(source_id.encode("utf-8")).hexdigest()[:16]
    folder = snapshot_dir / source_key
    folder.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = folder / f"{stamp}_{current_hash[:12]}.bin"
    write_atomic(path, content)
    return path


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
    latest_snapshot = previous.get("latest_snapshot") if previous else None

    # Snapshot is written BEFORE state is updated: if the write fails, the old
    # hash stays in state and the change is detected again on the next run.
    if previous is None:
        status = "First check: baseline saved."
        latest_snapshot = str(save_snapshot(source_id, content, current_hash))
    elif previous["sha256"] == current_hash:
        status = "No change detected."
    else:
        status = "CHANGE DETECTED!"
        latest_snapshot = str(save_snapshot(source_id, content, current_hash))

    state[source_id] = {
        "sha256": current_hash,
        "last_checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "size_bytes": len(content),
        "latest_snapshot": latest_snapshot,
    }
    write_atomic(state_file, (json.dumps(state, indent=2) + "\n").encode("utf-8"))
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