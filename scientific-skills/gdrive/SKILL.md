---
name: gdrive
description: Search and access Google Drive files using the mcp__gdrive__search MCP tool. Use when you need to find documents, spreadsheets, presentations, or other files stored in Google Drive.
---

# Google Drive Search

Search and retrieve files from Google Drive via the connected MCP gdrive server.

## Core Tool

**`mcp__gdrive__search`** -- Google Drive file search tool (requires MCP gdrive server)

## Usage

### Basic File Search

```
mcp__gdrive__search(query="<search term>")
```

Returns: filename, file ID, MIME type, modification date, web link, etc.

### Common Search Examples

```
# Find paper PDFs
mcp__gdrive__search(query="paper 2026 site:drive.google.com type:pdf")

# Search spreadsheets
mcp__gdrive__search(query="experiment data mimeType:application/vnd.google-apps.spreadsheet")

# Documents in a specific folder
mcp__gdrive__search(query="meeting notes in:folder")

# Find by keyword
mcp__gdrive__search(query="UDH clustering results")
```

---

## Key Use Cases

| Scenario | Query Example |
|----------|-----------|
| Paper/report PDFs | `"experiment name report"` |
| Google Spreadsheets | `"data analysis"` |
| Google Docs | `"meeting notes 2026"` |
| Presentations | `"presentation slides"` |
| Specific project files | `"project name"` |

---

## Notes

- **Only works in sessions where the MCP gdrive server is connected** (`mcp__gdrive__search` tool must be active)
- Search results are returned based on Google Drive search engine (includes filename and full-text content)
- File download/modification is outside this skill's scope -- separate Google Drive API integration required
- Search terms support both Korean and English

---

## Related Skills

- `pdf` -- For analyzing PDF files found on Drive
- `literature-review` -- Link to review writing after finding paper files
- `scientific-writing` -- Chain document search to writing tasks
