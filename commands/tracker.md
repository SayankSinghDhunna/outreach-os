---
description: Open the dashboard with editing on (mark DMs sent, log calls, add notes)
---
Start the local tracker in the background and open it:

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tracker_server.py" --open`

Run it in the background so this chat stays free. It listens on 127.0.0.1 only (the port is `tracker.port` in the
config, default 8765). If the port is already in use, the tracker is probably already running: just open
http://127.0.0.1:8765. Tell the user the address and that edits save straight into their CSVs.
