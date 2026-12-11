---
description: Run today's outreach: sync Gmail, follow-ups, find leads, write emails, draft or send, rebuild the dashboard
---
Load the `outreach` skill from this plugin and follow it exactly, in the user's Outreach OS workspace
(`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" where` prints it; `cd` there first).

Respect the mode in `outreach.config.json`: in draft mode nothing is sent, everything lands in Gmail drafts.
End with the short report the skill describes.
