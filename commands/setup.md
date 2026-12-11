---
description: Make your outreach workspace and fill in your settings (who you are, the offer, who to target)
argument-hint: "[folder, default ~/outreach] [--sample]"
---
Set up Outreach OS for the user.

1. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" init $ARGUMENTS`
   With `--sample` it makes a workspace full of made-up businesses so they can try the dashboard; say so clearly,
   and tell them to run setup again without `--sample` (in another folder) for their real outreach.
2. Without `--sample`: open the new `outreach.config.json` and fill it in with the user. Ask, in one short message:
   - their name and business, website, and one sentence on what they do and for whom
   - their services, a small free offer, and one line of real proof (or none yet)
   - who to target: one to three segments, where to find them, and what to notice (the angle)
   - whether to use the optional firm-size check (useful for firms where volume matters, e.g. law or accounting)
   - words that must never appear in emails (an old brand name, a client's name)
   - a postal address for the signature if they email US businesses (CAN-SPAM)
   Write their answers into the config. Keep `mode` as `"draft"`; explain that switching to `"send"` is their call
   once they trust the drafts.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cli.py" status` and fix anything it lists.
4. Tell them the next steps: connect Gmail in Claude's connector settings if it isn't yet, run `/outreach-os:run`,
   open the dashboard with `/outreach-os:tracker`, and `/outreach-os:schedule` to run it every morning.
