---
name: md-task-builder
description: Converts existing skills into `.md` instruction files for Claude web. Attach to claude.ai without local libraries and it runs via Python.
license: Proprietary
---

# MD Task Builder

Converts existing skills into **`.md` instruction files for Claude web**.
Attach to claude.ai without local libraries and it runs via Python.

## Usage

```
/md-task-builder [skill-name]
Example: /md-task-builder primer-design
```

## Available Templates

| File | Purpose | Covered features |
|------|------|-------------|
| [templates/primer-design.md](templates/primer-design.md) | Primer design | SDM (iPCR back-to-back), RE cloning |

## How to Use

1. Open the required `.md` file from `templates/`
2. Replace placeholders (`[...]`) with actual values
3. [claude.ai](https://claude.ai) -> paperclip icon -> attach `.md` -> send
4. Claude writes Python code + runs it + outputs results

## Principles for Adding New Templates

- Include algorithm guide (so Claude can implement without libraries)
- Clearly separate user input section and algorithm section
- Specify QC criteria
- Define output format
