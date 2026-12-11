---
description: Run /outreach-os:run every weekday morning (scheduled task recipe)
---
Help the user run Outreach OS every morning. Read `${CLAUDE_PLUGIN_ROOT}/docs/schedule.md` and follow it:

- In the Claude desktop app, if a scheduled-tasks tool is available, offer to create the task described there
  (ask for the time first; weekdays at 9:00 is the default). Its prompt is the one in the doc. Create it only after
  the user says yes.
- Otherwise show the cron (macOS/Linux) recipe from the doc, filled in with their workspace path
  (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" where`).

Remind them: the scheduled run uses their Claude plan and their Gmail connector, and draft mode stays on until they
change it.
