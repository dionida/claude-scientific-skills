---
name: asana-extended-api
description: |
  Extended REST API skill for Asana operations not covered by MCP tools.
  Supports task multi-homing (assigning tasks to multiple projects simultaneously),
  section creation/management, tag operations, portfolio management, project duplication,
  and batch operations via Python.

  Use this skill when:
  - Multi-homing tasks: "Add this task to another project", "Put this in team management too"
  - Section operations: "Create a section", "Move task to section"
  - Tag operations: "Add tags", "Create tag"
  - Unsupported MCP operations: "Duplicate project", "Add to portfolio"
  - Batch operations: "Move multiple tasks at once"
  - API keywords mentioned: addProject, removeProject, createSection, addTaskToSection,
    addTag, removeTag, duplicateProject, batch
---

# Asana Extended API

Direct REST API calls for Asana operations beyond MCP tool coverage.

## Execution Methods (Priority Order)

### Method 1: Chrome DevTools Console (Recommended, no PAT needed)

Leverage browser Asana session. **Key header: `X-Allow-Asana-Client: 1`**

```javascript
(async () => {
  const resp = await fetch('https://app.asana.com/api/1.0/tasks/TASK_GID/addProject?opt_silent=true', {
    method: 'POST',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
      'X-Requested-With': 'XMLHttpRequest',
      'X-Allow-Asana-Client': '1',
    },
    body: JSON.stringify({data: {project: 'PROJECT_GID'}})
  });
  return JSON.stringify({status: resp.status});
})();
```

**Important:** GET requests work with `credentials: 'include'` alone.
POST/PUT/DELETE **require** `X-Allow-Asana-Client: 1` header to return 200 (not 401).

For batch operations, maintain 300ms intervals: `await new Promise(r => setTimeout(r, 300))`.

### Method 2: Python + PAT (MCP Server or CLI)

When `ASANA_PAT` environment variable is set, use `scripts/asana_api.py` helper or MCP server.

```
Generate ASANA_PAT: https://app.asana.com/0/my-apps → Personal access token → New
Set (Windows): setx ASANA_PAT "2/xxxx/xxxx:xxxx"
```

Call via `scripts/asana_api.py` helper module or `scripts/mcp_server.py` (stdio MCP server).

## Supported APIs

### 1. Task → Project (Multi-homing)

Add tasks to additional projects or remove from projects. Does not delete from original project.

```python
# Add task to project
POST /tasks/{task_gid}/addProject
Body: {"data": {"project": "<project_gid>", "section": "<section_gid>(optional)"}}

# Remove task from project
POST /tasks/{task_gid}/removeProject
Body: {"data": {"project": "<project_gid>"}}
```

**Example:** Add "AcP Synthesis" task to both Nucleoside APIs and Team Management projects simultaneously.

### 2. Section Management

Create, update, delete sections within projects, and move tasks between sections.

```python
# Create section
POST /projects/{project_gid}/sections
Body: {"data": {"name": "Section Name"}}

# Add task to section (removes from other sections)
POST /sections/{section_gid}/addTask
Body: {"data": {"task": "<task_gid>"}}

# Delete section (empty sections only)
DELETE /sections/{section_gid}
```

### 3. Tag Management

Create tags and attach/remove them from tasks.

```python
# Create tag
POST /workspaces/{workspace_gid}/tags
Body: {"data": {"name": "Tag Name"}}

# Add tag to task
POST /tasks/{task_gid}/addTag
Body: {"data": {"tag": "<tag_gid>"}}

# Remove tag from task
POST /tasks/{task_gid}/removeTag
Body: {"data": {"tag": "<tag_gid>"}}
```

### 4. Portfolio Management

Create portfolios and add/remove projects.

```python
# Add item to portfolio
POST /portfolios/{portfolio_gid}/addItem
Body: {"data": {"item": "<project_gid>"}}

# Remove item from portfolio
POST /portfolios/{portfolio_gid}/removeItem
Body: {"data": {"item": "<project_gid>"}}
```

### 5. Project Duplication

Asynchronously duplicate projects including all tasks.

```python
POST /projects/{project_gid}/duplicate
Body: {"data": {"name": "Duplicated Project", "include": ["members","task_notes","task_assignee","task_subtasks","task_attachments","task_dates","task_dependencies","task_followers","task_tags","task_projects"]}}
```

### 6. Batch Operations

Combine multiple API calls into a single request (max ~10 per batch).

```python
POST /batch
Body: {
  "data": {
    "actions": [
      {
        "method": "POST",
        "relative_path": "/tasks/TASK_GID_1/addProject",
        "data": {"project": "PROJECT_GID"}
      },
      {
        "method": "POST",
        "relative_path": "/tasks/TASK_GID_2/addProject",
        "data": {"project": "PROJECT_GID"}
      }
    ]
  }
}
```

## Script Generation Pattern

Generate Python scripts in workspace folder based on user requests.
Import `scripts/asana_api.py` module for convenience.

```python
# Usage Example
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from asana_api import AsanaAPI

api = AsanaAPI()  # Auto-loads ASANA_PAT environment variable

# Add task to project
api.add_task_to_project("TASK_GID", "PROJECT_GID")

# Create section
section = api.create_section("PROJECT_GID", "New Section")

# Move task to section
api.add_task_to_section("SECTION_GID", "TASK_GID")

# Batch addProject
task_gids = ["GID1", "GID2", "GID3"]
api.batch_add_to_project(task_gids, "PROJECT_GID")
```

## Using html_notes (with Task Links)

Use `html_notes` field to create formatted descriptions with task links and mentions.
Same rules apply to MCP tool `html_notes` parameter.

### Supported Tags

```
<body>            — Root required (html_lacks_body error if missing)
<ul>, <li>        — Lists
<strong>, <em>    — Emphasis
<a data-asana-gid="GID"/>  — Task/project links (auto-expanded)
&#10;             — Line breaks
&lt; &gt;         — Escape < >
```

### ⚠️ Important: `<p>` tags not allowed

`<p>` tags cause **xml_parsing_error** in Asana parser. Use `&#10;` for line breaks instead.

### ⚠️ **Critical: UTF-8 Comments/Descriptions — NO curl, Python File Required**

**Forbidden (causes encoding corruption):**
```bash
# ❌ NEVER — Direct curl in Windows bash corrupts non-ASCII characters
curl -X POST https://app.asana.com/api/1.0/tasks/{gid}/stories \
  -d '{"data":{"html_text":"<body>Non-ASCII content</body>"}}'
```

**Required Method — Save Python file, then execute:**
```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io, json, urllib.request

# UTF-8 wrapper (Windows cp949 environment compatibility)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PAT = "your_asana_pat"
TASK_GID = "your_task_gid"

html_text = "<body>Non-ASCII content works here</body>"  # ✓ OK

body = json.dumps(
    {"data": {"html_text": html_text}},
    ensure_ascii=False  # ← REQUIRED: Preserves UTF-8
).encode("utf-8")

req = urllib.request.Request(
    f"https://app.asana.com/api/1.0/tasks/{TASK_GID}/stories",
    data=body,
    method="POST",
    headers={
        "Authorization": f"Bearer {PAT}",
        "Content-Type": "application/json; charset=utf-8",
    }
)
urllib.request.urlopen(req)
```

Execution:
```bash
/c/Users/Jahyun/anaconda3/python.exe script.py
```

### Task Link Example

```python
html = (
    '<body>'
    '<strong>Section Title</strong>&#10;'
    'Body content. Related task: <a data-asana-gid="1211779567725587"/>&#10;'
    '<ul><li>Item 1</li><li>Item 2</li></ul>'
    '</body>'
)
data = json.dumps({'data': {'html_notes': html}}, ensure_ascii=False).encode('utf-8')
req = urllib.request.Request(
    f'https://app.asana.com/api/1.0/tasks/{task_gid}',
    data=data, method='PUT',
    headers={
        'Authorization': f'Bearer {pat}',
        'Content-Type': 'application/json; charset=utf-8',
    }
)
```

`<a data-asana-gid="GID"/>` → Asana API automatically expands to task name + permalink.

---

## Caveats

- All REST APIs work on Asana Free plan (search_tasks requires Premium only).
- Rate limit: 1500 requests per minute. Each action in batch counts as 1 request.
- Multi-homing: Tasks can belong to max 20 projects.
- Section deletion: Only empty sections can be deleted; project's last section cannot be removed.
