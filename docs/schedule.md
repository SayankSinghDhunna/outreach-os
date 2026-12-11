# Run it every morning

The daily run is a normal Claude Code chat running `/outreach-os:run` in your workspace. Two ways to schedule it.

## Claude desktop app (recommended)

Scheduled tasks in the Claude desktop app run with your own connectors, so Gmail works with no setup.
Ask Claude: `/outreach-os:schedule`, or create a task by hand:

- **Name:** daily-outreach
- **When:** weekdays, 9:00
- **Folder:** your workspace (e.g. `~/outreach`)
- **Prompt:**

  ```
  /outreach-os:run
  Then notify me in one line only if someone replied, drafts are waiting, or something broke.
  ```

The first run may ask you to allow tools (web search, Gmail, `python3`). Approve them once and later runs go
through on their own.

## cron (macOS / Linux)

`claude -p` runs one chat without a window. Allow the tools it needs once in your workspace's
`.claude/settings.json` (Bash for `python3`, WebSearch, WebFetch and your Gmail connector's tools), then:

```bash
crontab -e
```

```
0 9 * * 1-5  cd ~/outreach && claude -p "/outreach-os:run" >> ~/outreach/run.log 2>&1
```

The Mac must be awake at that time. Check `run.log` the first few mornings.

## What a scheduled run will never do

- Send in draft mode (the default). Everything lands in Gmail drafts for you to read and send.
- Go over your daily caps, email an address twice, follow up more than twice, or answer someone who replied.
- Send a DM or make a call.
