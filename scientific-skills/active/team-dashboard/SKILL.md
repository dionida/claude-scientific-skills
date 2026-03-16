---
name: team-dashboard
description: "Skill for querying Ribose team member Asana status and discussion integration. (1) Auto-query Asana tasks when a team member's name is mentioned (e.g., 'Yudam status'), (2) project-level progress/deadline status, (3) cross-reference related project resources, (4) real-time status lookup during discussions. Triggers: 'Asana status', 'team member tasks', 'progress', 'upcoming deadline'. Note: Do NOT trigger this skill when '팀' (team) is used alone — '팀' refers to Claude Code Agent Teams. Only trigger when Asana-related keywords (Asana, task, team member name, deadline, progress) are present."
---

# Team Dashboard (Per-Member Asana Status Query)

> **Trigger Rule**: Do NOT invoke this skill when "team" is mentioned alone. "Team" = Claude Code Agent Teams. Asana queries are only triggered when accompanied by Asana context keywords: "Asana", "task", a team member's real name (Yudam, Seohyun, etc.), "deadline", "progress".

Skill for querying per-member and per-project status in the Ribose team Asana workspace, and for real-time reference during discussions/meetings.

## How to Use MCP Tools

**MCP tools are called directly by the main model. Do NOT delegate to sub-agents.**
(Sub-agents cannot access MCP tools)

Available MCP tools (`asana-extended` server):
- `asana_get_tasks(project_id, opt_fields, limit)` — project task list
- `asana_get_task(task_gid, opt_fields)` — task details (including notes)
- `asana_get_project_task_counts(project_id)` — completion rate
- `asana_search_tasks_in_workspace(workspace_gid, text, opt_fields)` — keyword search

## Workspace & Team Info

```
Workspace: Ribose team (GID: 1202946172929462)
```

### Team Member Mapping (Name → GID)

```
Jahyun Lee (PI)  → 1202946172861105  jahyunlee082@gmail.com
Yudam Kim        → 1206785467601510  fogree@korea.ac.kr
Jiwon Kim        → 1206415808608485  gogokiru29@naver.com
Seohyun Jang     → 1209566337407843  tjgus1098@naver.com
Hojun Kim        → 1211203914550274  hojun000331@naver.com
Yoonju           → 1202947125854982  wooknjoo50@gmail.com
Imsoo Kang       → 1203628275591657  rkddlatn7473@naver.com
Seonghyun Park   → 1205439025541060  delate2137@naver.com
Seohyuk Kim      → 1205439025542118  kshpiano116@naver.com
Chaeyeon Shin    → 1205439025541058  kiv0818@naver.com
Junghwa Jang     → 1205432756567100  wjdghk0242@naver.com
Geon Pyo         → 1205439025541054  gen6773@naver.com
lilik krisna     → 1205439025542122  lilikkrisnamukti@gmail.com
Junho Park       → 1203628275610421  ahee4747@naver.com
Juhyun Lee       → 1204954542012371  leeju01@korea.ac.kr
Sunhee Kim       → 1205439025541056  33shkim@naver.com
```

### Project Mapping

```
Primary active projects:
├─ Enzymatic Nucleoside APIs       → 1203520533771201  (Yudam-focused)
├─ D-Gal to DL-Tag               → 1207549530067901  (Jiwon-focused)
├─ [Hanmi] Aldaric acids          → 1209503367534283  (Seohyun+Hojun)
├─ Cloning and Strains            → 1205504956716782  (multiple members)
├─ L-Ribose production            → 1203828166717600  (Jahyun)
├─ D-Ribose production            → 1202968410293444  (Jahyun)
├─ Methods & maintenance          → 1202946550171010  (shared)

Reference projects:
├─ [Kyungpook] Troubleshooting    → 1205432756567083  (Junghwa)
├─ Korea Univ Undergrad Intern    → 1206415808608498  (interns)
└─ Python                         → 1206118091459210  (education)
```

---

## Fallback When MCP Not Connected: Chrome JS

When the Asana MCP tools (`asana_get_tasks`, etc.) are not available in the current session or ASANA_PAT is missing,
generate a **Chrome JS script using the browser's logged-in session** and provide it to the user.

### Fallback Detection Condition

If `asana_get_tasks` is not in the MCP tool list → switch to Chrome JS mode

### Chrome JS Common Pattern

```javascript
// Key: credentials:'include' + X-Allow-Asana-Client:'1' headers
const r = await fetch(URL, {
  credentials: 'include',
  headers: { 'X-Allow-Asana-Client': '1', 'Accept': 'application/json' }
});
const json = await r.json();
```

- Open F12 → Console in a browser where Asana is logged in, then paste and run
- No PAT needed; authenticates via browser session cookie
- GET requests work without headers; POST requires `X-Allow-Asana-Client: 1`

### Fallback Script Templates

#### M1 Fallback: Team Member Status Query

```javascript
// {member_name} status query — run in Asana browser console (F12)
(async () => {
  const PROJECTS = [{gid: '{PROJECT_GID}', name: '{PROJECT_NAME}'}]; // member's primary projects
  const ASSIGNEE_GID = '{ASSIGNEE_GID}'; // member GID
  const FIELDS = 'name,assignee.name,assignee.gid,due_on,completed,completed_at,created_at,gid';
  const today = new Date().toISOString().slice(0,10);
  const week = new Date(Date.now()+7*864e5).toISOString().slice(0,10);

  let all = [];
  for (const p of PROJECTS) {
    let offset = null;
    do {
      let url = `https://app.asana.com/api/1.0/projects/${p.gid}/tasks?opt_fields=${FIELDS}&limit=100`;
      if (offset) url += `&offset=${offset}`;
      const j = await (await fetch(url, {credentials:'include', headers:{'X-Allow-Asana-Client':'1'}})).json();
      (j.data||[]).filter(t => t.assignee?.gid === ASSIGNEE_GID).forEach(t => all.push({...t, _project: p.name}));
      offset = j.next_page?.offset || null;
    } while (offset);
  }

  const overdue = all.filter(t => !t.completed && t.due_on && t.due_on < today);
  const thisWeek = all.filter(t => !t.completed && t.due_on && t.due_on >= today && t.due_on <= week);
  const inProgress = all.filter(t => !t.completed && !t.due_on);
  const recentDone = all.filter(t => t.completed && t.completed_at >= new Date(Date.now()-7*864e5).toISOString());

  console.log('🔴 Overdue:', overdue.map(t=>({name:t.name, due:t.due_on, project:t._project})));
  console.log('🟡 Due this week:', thisWeek.map(t=>({name:t.name, due:t.due_on})));
  console.log('🟢 In progress:', inProgress.map(t=>({name:t.name, project:t._project})));
  console.log('✅ Recently completed:', recentDone.map(t=>({name:t.name, done:t.completed_at?.slice(0,10)})));
  console.log(`Completion rate: ${all.filter(t=>t.completed).length}/${all.length}`);
})();
```

#### M3 Fallback: Keyword Search

```javascript
// {keyword} search — run in Asana browser console (F12)
(async () => {
  const PROJECTS = [
    {gid: '1202946550171010', name: 'Methods & maintenance'},
    {gid: '1205504956716782', name: 'Cloning and Strains'},
    {gid: '1203520533771201', name: 'Enzymatic Nucleoside APIs'},
    // insert additional project GIDs
  ];
  const KEYWORDS = ['{keyword1}', '{keyword2}'];
  const FIELDS = 'name,assignee.name,completed,completed_at,created_at,gid,notes';

  const results = [];
  for (const p of PROJECTS) {
    let offset = null;
    do {
      let url = `https://app.asana.com/api/1.0/projects/${p.gid}/tasks?opt_fields=${FIELDS}&limit=100`;
      if (offset) url += `&offset=${offset}`;
      const j = await (await fetch(url, {credentials:'include', headers:{'X-Allow-Asana-Client':'1'}})).json();
      (j.data||[]).forEach(t => {
        const hay = (t.name + ' ' + (t.notes||'')).toLowerCase();
        if (KEYWORDS.some(k => hay.includes(k.toLowerCase())))
          results.push({project: p.name, gid: t.gid, name: t.name,
            assignee: t.assignee?.name||'-', completed: t.completed,
            date: (t.completed_at||t.created_at||'').slice(0,10), notes: (t.notes||'').slice(0,200)});
      });
      offset = j.next_page?.offset || null;
    } while (offset);
  }
  console.table(results);
  return JSON.stringify(results, null, 2);
})();
```

#### M4 Fallback: Upcoming Deadline Full Query

```javascript
// Full team upcoming deadline query — run in Asana browser console (F12)
(async () => {
  const PROJECTS = [
    {gid:'1203520533771201', name:'Enzymatic Nucleoside APIs'},
    {gid:'1207549530067901', name:'D-Gal to DL-Tag'},
    {gid:'1209503367534283', name:'Aldaric acids'},
    {gid:'1205504956716782', name:'Cloning and Strains'},
    {gid:'1203828166717600', name:'L-Ribose'},
    {gid:'1202968410293444', name:'D-Ribose'},
  ];
  const today = new Date().toISOString().slice(0,10);
  const week = new Date(Date.now()+7*864e5).toISOString().slice(0,10);
  const two = new Date(Date.now()+14*864e5).toISOString().slice(0,10);
  const FIELDS = 'name,assignee.name,due_on,completed,gid';

  const overdue=[], thisWeek=[], nextWeek=[];
  for (const p of PROJECTS) {
    const j = await (await fetch(
      `https://app.asana.com/api/1.0/projects/${p.gid}/tasks?opt_fields=${FIELDS}&limit=100`,
      {credentials:'include', headers:{'X-Allow-Asana-Client':'1'}}
    )).json();
    (j.data||[]).filter(t=>!t.completed && t.due_on).forEach(t => {
      const row = {project:p.name, name:t.name, due:t.due_on, assignee:t.assignee?.name||'-'};
      if (t.due_on < today) overdue.push(row);
      else if (t.due_on <= week) thisWeek.push(row);
      else if (t.due_on <= two) nextWeek.push(row);
    });
  }
  console.log('🔴 Overdue:'); console.table(overdue);
  console.log('🟡 This week:'); console.table(thisWeek);
  console.log('🔵 Next week:'); console.table(nextWeek);
})();
```

### Fallback Application Rules

1. Detect no MCP tools → inform user "MCP not connected. Switching to Chrome JS query."
2. Fill in the `{variable}` parts of the templates above based on the request (member name/keyword/function)
3. When user pastes back the script output → parse and format using M1/M3/M4 output format
4. Look up member GIDs from the "Team Member Mapping" table above; project GIDs from the "Project Mapping" table

---

## Core Functions

### M1: Team Member Status Query

#### Trigger
- "{name} status", "what is {name} working on?"
- "Yudam task", "Seohyun progress"
- "full team status"

#### Execution Procedure

```
1. Member name → GID mapping (table above)
2. Asana API calls:
   ├─ asana_get_tasks(project={related project}, opt_fields=name,assignee.name,due_on,completed,completed_at,modified_at,permalink_url)
   │  → filter for tasks assigned to that member
   ├─ iterate multiple projects (member's primary projects first)
   └─ sort incomplete tasks by due_on
3. Output:
   ├─ In-progress (incomplete) task list + due dates
   ├─ Recently completed tasks (within 7 days)
   ├─ Overdue tasks (due_on < today & !completed)
   └─ Completion rate (completed/total)
```

#### Output Format

```
═══════════════════════════════════════════════════
        {member_name} Status ({date})
═══════════════════════════════════════════════════
Completion: {completed}/{total} ({rate}%)

🔴 Overdue:
├─ [{task_name}]({permalink_url}) (due: {due_on}, {days} days late)
└─ [{task_name}]({permalink_url}) (due: {due_on}, {days} days late)

🟡 Due this week:
├─ [{task_name}]({permalink_url}) (due: {due_on})
└─ [{task_name}]({permalink_url}) (due: {due_on})

🟢 In progress:
├─ [{task_name}]({permalink_url}) [{project_name}]
└─ [{task_name}]({permalink_url}) [{project_name}]

✅ Recently completed (7 days):
├─ [{task_name}]({permalink_url}) (completed: {completed_at})
└─ [{task_name}]({permalink_url}) (completed: {completed_at})
═══════════════════════════════════════════════════
```

### M2: Project Progress Query

#### Trigger
- "{project_name} progress", "Nucleoside status"
- "per-project progress", "overall completion rate"

#### Execution Procedure

```
1. Project name → GID mapping
2. asana_get_project_task_counts(project_id, opt_fields=num_tasks,num_incomplete_tasks,num_completed_tasks)
3. asana_get_tasks(project, opt_fields=...) → classify by member
4. Output: project completion rate + per-member contribution
```

### M3: Reference Material Cross-Reference

#### Trigger
- Mention of method, protocol, or past results during discussion
- "find tasks related to {keyword} in {project}"
- "{experiment} results that the intern did"

#### Execution Procedure

```
1. Extract keywords
2. Search related project tasks:
   ├─ Methods & maintenance (shared protocols)
   ├─ Korea Univ Undergrad Intern (basic experiment data)
   ├─ [Kyungpook] (troubleshooting records)
   └─ Related tasks within the target project
3. Fetch task details (asana_get_task → notes/html_notes)
4. Return summarized relevant information
```

#### Output Format

```
📎 Reference: "{keyword}"
──────────────────────────────────────
Source: {project_name} > [{task_name}]({permalink_url})
Assignee: {assignee} | Completed: {date}
Content: {notes summary}
──────────────────────────────────────
```

### M4: Upcoming Deadline Alert

#### Trigger
- "upcoming deadline", "due this week"
- "overdue tasks", "overdue"

#### Execution Procedure

```
1. Iterate all active projects
2. Filter incomplete tasks by due_on:
   ├─ 🔴 Overdue (due_on < today)
   ├─ 🟡 This week (today ≤ due_on ≤ today+7)
   └─ 🔵 Next week (today+7 < due_on ≤ today+14)
3. Group by member and output
```

---

## Integration with research-discussion

### Auto-Invoke Rules During Discussion

team-dashboard is automatically invoked under the following conditions during a research-discussion session:

| Discussion Situation | Auto-Invoke | Purpose |
|----------------------|------------|---------|
| Team member name + experiment results | M1 (member status) | Provide task context for that member |
| "Experiment done previously" mentioned | M3 (cross-reference) | Search related past experiment records |
| Action item derived | → Create Asana task | disc:action → asana_create_task |
| Meeting start | M4 (upcoming deadlines) | Full-team urgent status briefing |

### Integration Data Flow

```
research-discussion M1 (interpretation)
    │ detect member name/project
    ↓
team-dashboard M1/M3 invoked
    │ return Asana tasks + reference materials
    ↓
used as context in research-discussion
    │ (reference past experiment conditions during interpretation)
    ↓
discussion complete → action items derived
    ↓
asana_create_task(project_id, name, assignee, due_on, notes)
    │ discussion conclusion → auto-create Asana task
    ↓
also recorded in disc:action
```

---

## M5: Deadline Recommendation and Complexity Analysis

### Trigger
- "when is a good deadline?", "recommend a deadline"
- "how long will this experiment take?", "set a schedule"
- Task created without due_on → auto-recommend

### Experiment Complexity Classification

```
┌─────────────────────────────────────────────────────────────┐
│ Level 1: Simple (1-3 days)                                   │
│ ├─ HPLC analysis, Bradford assay, SDS-PAGE                  │
│ ├─ Repeat experiments using existing protocol                │
│ ├─ Stock solution prep, buffer preparation                   │
│ └─ Literature review, data organization                      │
├─────────────────────────────────────────────────────────────┤
│ Level 2: Moderate (3-7 days)                                 │
│ ├─ Protein expression & purification (single enzyme)        │
│ ├─ Enzyme activity assay (1-2 conditions)                    │
│ ├─ PCR + Cloning (existing vector/primers)                   │
│ ├─ Single-enzyme reaction optimization (1 variable)          │
│ └─ Cell stock preparation                                    │
├─────────────────────────────────────────────────────────────┤
│ Level 3: Complex (1-2 weeks)                                 │
│ ├─ Multi-enzyme cascade reaction setup                       │
│ ├─ Cloning (new gene + new vector construction)              │
│ ├─ Enzyme reaction optimization (multi-variable, factorial)  │
│ ├─ Co-expression system construction                         │
│ └─ Substrate/product purification and analytical method dev  │
├─────────────────────────────────────────────────────────────┤
│ Level 4: Long-term (2-4+ weeks)                              │
│ ├─ Novel reaction pathway design + validation                │
│ ├─ Enzyme engineering (mutation library screening)           │
│ ├─ Scale-up (mL → L)                                         │
│ ├─ Full pipeline: biomass pretreatment → reaction → analysis │
│ └─ Manuscript writing + Figures + SI completion              │
└─────────────────────────────────────────────────────────────┘
```

### Recommendation Logic

```
Input: task name/description + member + project context
    ↓
Step 1: Determine complexity
  ├─ Extract keywords from task name (cloning, expression, purification, reaction, optimization, etc.)
  ├─ Factor in project characteristics (Nucleoside > Aldaric > Cloning in typical complexity)
  └─ Classify as Level 1-4
    ↓
Step 2: Factor in member capability/history
  ├─ Analyze past similar task completion duration (completed_at - created_at)
  ├─ Current number of in-progress tasks (parallel workload)
  ├─ Recent completion velocity (tasks completed per week)
  └─ Experience level: count of completed tasks of this type
    ↓
Step 3: Schedule adjustment factors
  ├─ Predecessor task dependencies (e.g., cloning → expression → reaction)
  ├─ Equipment wait times (HPLC, incubators, shared equipment)
  ├─ Exclude weekends/holidays
  ├─ Concurrent task count (3+ tasks → +30% buffer)
  └─ Experiment failure probability (new experiment +50% buffer, repeat +20%)
    ↓
Step 4: Output recommendation
```

### Output Format

```
═══════════════════════════════════════════════════
        Deadline Recommendation
═══════════════════════════════════════════════════
Task: {task_name}
Assignee: {assignee}

Complexity: Level {N} ({label})
Rationale:
├─ {keyword 1} → {complexity factor}
├─ {keyword 2} → {complexity factor}
└─ Avg. similar past experiment duration: {N} days

Member workload:
├─ Currently in progress: {N} tasks
├─ Due this week: {N} tasks
└─ Weekly completion velocity: {N} tasks/week

Recommended deadline: {recommended_due_on}
├─ Base duration: {base_days} days
├─ Load buffer: +{buffer_days} days
├─ Predecessor wait: +{dependency_days} days
└─ Total: {total_days} days → {date}

Alternatives:
├─ Optimistic: {optimistic_date} ({base_days} days)
├─ Realistic: {realistic_date} ({total_days} days) ★ Recommended
└─ Conservative: {conservative_date} ({total_days * 1.5} days)
═══════════════════════════════════════════════════
```

### Per-Member Experiment Velocity Baselines (from Asana history)

```
Jahyun:  4-5 tasks/week, capable of Level 3 independently
Yudam:   2-3 tasks/week, Nucleoside specialist (Level 3 independent)
Jiwon:   1-2 tasks/week, D-Gal and cloning focused
Seohyun: 1-2 tasks/week, Aldaric acids + cloning
Hojun:   new member (no baseline → use conservative estimate)
```

### Automatic Deadline Management

Automatically applied when creating action items from discussion:

```
disc:action derived
    ↓
Auto-determine complexity (M5 Steps 1-3)
    ↓
asana_create_task(
  name="{action_item}",
  assignee="{member GID}",
  due_on="{recommended deadline}",
  notes="Complexity Level {N}, recommendation rationale: {summary}"
)
    ↓
Present recommended deadline to user → confirm/modify
```

---

## Task Creation Principles

### Basic Rules

1. **Workspace**: Always use `Ribose team (GID: 1202946172929462)`
   - Be careful not to create tasks in other workspaces (FBE, FBE-FBR joint research, etc.)
2. **Assignee**: If not specified, default to `me` (Jahyun Lee)
3. **Deadline**: If not explicitly mentioned, auto-recommend via M5 complexity analysis

### html_notes Usage Rules

When line breaks or lists are needed in task notes, always use `html_notes` (no `\n` literal in the `notes` parameter):

```python
# Wrong: using \n in notes
asana_create_task(name="task name", notes="item A\nitem B")

# Correct: use html_notes
asana_create_task(
  name="task name",
  html_notes="<body><ul><li>item A</li><li>item B</li></ul></body>"
)
# Line break only: <body>first line\nsecond line</body>  (actual newline character)
# Forbidden tags: <p>, <br>, &#10;
```

**Always include permalink_url in opt_fields**: When querying tasks, always include `permalink_url` in `opt_fields` to provide `[task_name](permalink_url)` formatted links in output.

### Checkbox Items → Create as Subtasks

Instead of writing numbered lists in Asana notes, **create items that need checkboxes as subtasks**.

```python
# Wrong: write as list in notes
asana_create_task(
  name="task name",
  notes="1. item A\n2. item B"
)

# Correct: create each item as a subtask
parent_task = asana_create_task(name="task name", workspace=RIBOSE_GID, assignee="me")
asana_create_task(name="item A", parent=parent_task.gid, assignee="me")
asana_create_task(name="item B", parent=parent_task.gid, assignee="me")
```

**When to apply:**
- User says "as checkboxes", "per item", "as a list" → subtasks
- Action items from discussion with 2+ detailed items to verify → subtasks
- Simple memo-style notes → write in notes field

---

## API Call Optimization (Token Conservation)

### Principles
1. **Always specify opt_fields**: Request only needed fields (name,assignee.name,due_on,completed,completed_at,modified_at,permalink_url) — **permalink_url is required**
2. **Set limit**: Maximum 100 per project, paginate if needed
3. **Cache results**: Minimize re-querying the same project within a session
4. **Progressive queries**: whole → specific project → specific task, only as much as needed

### Query Priority (per member)
```
Yudam   → Enzymatic Nucleoside APIs > Cloning
Jiwon   → D-Gal to DL-Tag > Cloning > Aldaric
Seohyun → Aldaric acids > Cloning
Hojun   → Aldaric acids > Cloning
Jahyun  → all projects (PI)
```

---

## Notes

- Asana Free plan: advanced search (search_tasks) not available → use get_tasks + client-side filtering
- Per-member project mappings require periodic updates
- Do not record sensitive research data in detail in task notes
- During discussions, only pull key information from Asana (avoid excessive API calls)
