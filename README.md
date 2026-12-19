# Document Monitor

A small Python portfolio project for tracking changes to public webpages and,
eventually, identifying newly published documents.

## Start here (Mac + VS Code)

You need Python 3.9 or newer. There are no packages to install.

1. Unzip the starter.
2. Open the extracted `document-monitor-starter` folder in VS Code.
3. Select **Terminal > New Terminal**. Run:

   ```bash
   python3 monitor.py demo.html
   ```

   Expected: `First check: baseline saved.`

4. Run the same command again. Expected: `No change detected.`
5. Open `demo.html` in VS Code, change one line of text, and save it with Cmd+S.
6. Run the command a third time. Expected: `CHANGE DETECTED!`

The demo uses a fictional page so you can practice without relying on a website.

## Monitor a public webpage

```bash
python3 monitor.py https://example.com/
```

Replace the example address with a public page you are permitted to monitor.
Run the same command later to see whether it changed. Use modest request rates
and follow applicable website policies. No authentication or bypassing access
controls is needed.

## What the program does

- `fetch_content()` reads the webpage or local file as bytes.
- `fingerprint()` calculates its SHA-256 hash.
- `load_state()` reads the previous results from a JSON file.
- `check_source()` compares old and new hashes and saves the latest result.

A hash is like a content fingerprint. If one byte changes, the fingerprint will
almost certainly change. The JSON file remembers the baseline between runs and
tracks multiple sources separately.

## Your first coding challenge

Right now, the tool detects that something changed but does not preserve the
new content. In the `else` branch in `check_source()`, add code to save the
new content to a file in a `snapshots` folder.

Hints:

- `content` already holds the bytes.
- `Path("snapshots").mkdir(exist_ok=True)` will create a folder if needed.
- `Path.write_bytes(content)` will write bytes to a file.
- You will need a unique name so that later snapshots don't overwrite earlier
  ones (for example, UTC date/time plus part of the hash).

Success: Change the demo, run the monitor, and confirm a new snapshot exists.
Make one more change and confirm you still have both files.

## Tests (optional)

```bash
python3 -m unittest -v
```

The tests use isolated temporary files and do not need internet access.

## Where to take this next

1. Keep historical snapshots of changes.
2. Extract links to PDFs and flag newly added links.
3. Extract text and metadata from downloaded PDFs.
4. Store events in SQLite and add a searchable CLI.
5. Schedule checks and export an investigative change report.

## Current limitations

This starter is a manually run, raw-byte change detector. Cosmetic HTML edits,
dynamic timestamps, and advertisements can trigger alerts. It does not yet
extract documents, determine what changed, preserve snapshots, or run on a
schedule. It supports ordinary HTTP(S) content and local files up to 5 MB.
