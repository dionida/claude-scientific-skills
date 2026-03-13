---
name: onedrive
description: Access and search Microsoft OneDrive files using the MCP onedrive server. Use when you need to find or work with files stored in OneDrive/SharePoint.
---

# OneDrive File Access

Search and access files from Microsoft OneDrive via the connected MCP onedrive server.

## Core Tool

**MCP onedrive server tools** -- OneDrive/SharePoint file access (requires MCP onedrive server)

## Usage

### File Search

Search and access files using tools provided by the OneDrive MCP server:

```
# Search by filename or keyword
onedrive_search(query="<search term>")

# List files in a specific folder
onedrive_list(path="<folder path>")
```

### Common Search Examples

```
# Search paper folder
onedrive_search(query="paper 2026")

# Find presentation files
onedrive_search(query="presentation pptx")

# Experiment data files
onedrive_search(query="experiment data xlsx")

# Specific OneDrive account path
onedrive_list(path="OneDrive - Hoseo University/papers")
```

---

## Key Use Cases

| Scenario | Description |
|----------|------|
| Papers/reports | Search PDF, DOCX stored in OneDrive |
| University OneDrive | Access Hoseo University/Korea University OneDrive files |
| Presentations | Search and review PPTX files |
| Experiment data | Search Excel/CSV files |
| SharePoint documents | Access team shared documents |

---

## Connected OneDrive Accounts (Current Environment)

- `OneDrive - Hoseo University` -- `c:\Users\Jahyun\OneDrive - Hoseo University\`
- `OneDrive - Korea University` -- `c:\Users\Jahyun\OneDrive - Korea University\repository`

> To access locally synced paths directly, use the Bash tool to read files.

---

## Notes

- **Remote OneDrive API only works in sessions where the MCP onedrive server is connected**
- Locally synced files can be accessed directly with Bash/Read tools (no MCP needed)
- File modification/upload requires separate Microsoft Graph API integration
- Permission check required when accessing SharePoint document libraries

---

## Related Skills

- `pdf` -- Analyze PDF files found on OneDrive
- `docx` -- Read/edit Word documents
- `xlsx` -- Process Excel files
- `pptx` -- Analyze PowerPoint files
