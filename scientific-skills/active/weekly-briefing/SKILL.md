---
name: weekly-briefing
description: Run at the start of each week (Monday) to get a consolidated overview of what to focus on this week. Consolidates Asana, GitHub, OneDrive, and Google Calendar data.
license: Proprietary
---

# Weekly Briefing Skill

Run at the start of each week (Monday) to get a consolidated overview of what to focus on this week.

## Execution Order

```
[0] Check public holidays (CEO directly)
[1] Reference Notion history (CEO MCP -- notion-fetch)
[2] Run in parallel:
    +-- bash: python collect_all.py  -> Save Asana + GitHub + OneDrive JSON
    +-- CEO MCP: gcal_list_events    -> Query Calendar
[3] Read result files + consolidate Calendar results
[4] Write briefing + output
[5] Update Notion (CEO MCP -- notion-update-page)
```

## [2] Script Execution

```bash
C:/Users/Jahyun/anaconda3/python.exe \
  "C:/Users/Jahyun/claude-scientific-skills/scientific-skills/weekly-briefing/scripts/collect_all.py"
```

Result files (C:\Users\Jahyun\lab-analyses\temp\):
- `briefing_asana.json`   -- overdue / due_this_week / new_this_week
- `briefing_github.json`  -- recent commits per repo
- `briefing_onedrive.json` -- files changed in last 7 days

### scripts/ Directory Structure

```
weekly-briefing/scripts/
+-- collect_all.py        -- Unified execution entry point (calls the 3 above + 2 below)
+-- collect_asana.py      -- Asana task collection (asana-extended-api integration)
+-- collect_github.py     -- GitHub PR/commit/issue collection
+-- collect_onedrive.py   -- OneDrive recent changed file collection
+-- collect_orders.py     -- Reagent order status collection
+-- collect_reagents.py   -- Reagent inventory status collection
+-- google_auth.py        -- Google API authentication helper
```

### Asana Integration (asana-extended-api skill)

`collect_asana.py` directly imports and uses the `AsanaAPI` class from `asana-extended-api/scripts/asana_api.py`:

```python
import sys
sys.path.insert(0, r"C:\Users\Jahyun\claude-scientific-skills\scientific-skills\asana-extended-api\scripts")
from asana_api import AsanaAPI
from pathlib import Path
import json

secrets = json.loads(Path("~/.claude/secrets.json").expanduser().read_text())
api = AsanaAPI(token=secrets["ASANA_PAT"])
```

Collected items: `overdue`, `due_this_week`, `new_this_week` (created within 7 days)

### GitHub Integration

`collect_github.py` calls the REST API with `GITHUB_PAT` to collect PRs/issues/commits:

```python
secrets = json.loads(Path("~/.claude/secrets.json").expanduser().read_text())
headers = {"Authorization": f"Bearer {secrets['GITHUB_PAT']}"}
# GET https://api.github.com/repos/{owner}/{repo}/commits?since={7 days ago}&per_page=10
# GET https://api.github.com/repos/{owner}/{repo}/pulls?state=open
# GET https://api.github.com/repos/{owner}/{repo}/issues?state=open&since={7 days ago}
```

### Google Drive Integration (gdrive MCP)

CEO queries directly via MCP during briefing run (not included in scripts):

```
mcp__gdrive__search(query="modifiedTime > '{7 days ago}' order by modifiedTime desc", pageSize=10)
```

Include recently changed shared drive files in the briefing.

## [2] Calendar MCP (CEO directly)

```
gcal_list_events(
  calendarId="primary",
  timeMin=<this week's Monday 00:00 KST>,
  timeMax=<this week's Sunday 23:59 KST>
)
```

## [5] Notion Update

- Page: Ribose Team Research Overview (315f91ac-a96f-8136-9f05-cf398f64b801)
- Format: Create subpage with weekly briefing date as title

---

## Briefing Output Format

```markdown
# Weekly Briefing -- YYYY-MM-DD

## Asana
- Overdue (immediate): N items -- [task name](permalink_url) format with links
- Due this week: N items
- New: N items

## This Week's Schedule
- [Day] [Time] [Event name]

## OneDrive Recent Changes (7 days)
- Hoseo: [filename] (date)
- Korea University: [filename] (date)

## Google Drive Recent Changes (7 days)
- [filename] (date, shared by)

## GitHub Activity
- [repo name]: N commits (last: YYYY-MM-DD), N open PRs, N open issues
```

## Notes

- Calendar: `gcal_list_events` calendarId is `primary` (jahyunlee082@gmail.com)
- Asana `asana_search_tasks` is Premium-only -- use `get_tasks`
- When creating Notion subpage, parent page_id: `315f91aca96f81369f05cf398f64b801`
