---
name: msds-lookup
description: Retrieves MSDS (Material Safety Data Sheet) information for chemicals using PubChem REST API and evaluates hazard levels based on GHS classification.
license: Proprietary
---

# MSDS Lookup Skill

## Overview

A skill that retrieves MSDS (Material Safety Data Sheet) information for chemicals using the PubChem REST API,
and automatically evaluates hazard levels based on GHS (Globally Harmonized System) classification.

## Features

### 1. Chemical Search
- **Name search**: Search by common name or IUPAC name
- **CAS number search**: Search by CAS Registry Number
- **Batch search**: Look up multiple chemicals at once

### 2. Information Retrieved
- IUPAC name
- Molecular Formula
- Molecular Weight
- PubChem CID
- GHS classification data (hazard statements, pictograms, signal words)

### 3. Hazard Classification
Automatic 3-level hazard classification:

| Level | Criteria | Action |
|-------|----------|--------|
| **HIGH** | Signal word "Danger", acute toxicity, carcinogen, explosive, pyrophoric | Separate safety section, fume hood required |
| **MEDIUM** | Signal word "Warning", irritant, flammable, corrosive | Follow standard handling guidelines |
| **LOW** | No significant hazard keywords, GRAS | General handling allowed |

### 4. Caching
- Path: `~/.claude/msds_cache/`
- Format: JSON (MD5 hash filename)
- Expiry: 30 days
- Auto-management: Expired cache auto-deleted

## Installation

No additional packages required. Uses only Python 3.8+ standard library.

## Usage

### CLI

```bash
# Basic demo (ethanol, acetonitrile, sodium hydroxide)
python msds_lookup.py

# Search by name
python msds_lookup.py --name "acetonitrile"

# Search by CAS number
python msds_lookup.py --cas "75-05-8"

# Batch search
python msds_lookup.py --batch "ethanol,acetonitrile,sodium hydroxide"

# Ignore cache
python msds_lookup.py --name "ethanol" --no-cache

# Clear all cache
python msds_lookup.py --clear-cache

# Verbose logging
python msds_lookup.py --name "ethanol" --verbose
```

### Python API

```python
from msds_lookup import lookup_chemical, lookup_batch, classify_hazard

# Single lookup
result = lookup_chemical(name="acetonitrile")
print(result["hazard"]["level"])  # "HIGH"
print(result["molecular_formula"])  # "C2H3N"

# Lookup by CAS number
result = lookup_chemical(cas="75-05-8")

# Batch lookup
results = lookup_batch(["ethanol", "acetonitrile", "sodium hydroxide"])
for r in results:
    print(f"{r['query']}: {r['hazard']['level']}")

# Lookup without cache
result = lookup_chemical(name="ethanol", use_cache=False)
```

### Integration with hypothesis-generation skill

Automatically called after step 6 (experiment design) of the hypothesis-generation skill:

```python
from msds_lookup import lookup_chemical

# Extract list of chemicals used in the experiment
chemicals = ["formate", "galactose", "acetonitrile"]

# Look up each substance and classify hazard
for chem in chemicals:
    result = lookup_chemical(name=chem)
    hazard = result.get("hazard", {})
    print(f"{chem}: {hazard.get('level', 'UNKNOWN')}")
```

## Output Format

### Single Result
```
  acetonitrile [HIGH]
    IUPAC: acetonitrile
    Formula: C2H3N
    MW: 41.05 g/mol
    Hazard: HIGH - Signal word: Danger. Matched: toxic, flammable
    GHS Statements (3):
      - H225: Highly flammable liquid and vapour
      - H302+H312+H332: Harmful if swallowed, in contact with skin or if inhaled
      - H319: Causes serious eye irritation
```

### Summary Table
```
  Summary Table:
  ------------------------------------------------------------
  Chemical                  Hazard     Formula         MW
  ------------------------------------------------------------
  ethanol                   MEDIUM     C2H6O           46.07
  acetonitrile              HIGH       C2H3N           41.05
  sodium hydroxide          HIGH       NaHO            40.00
  ------------------------------------------------------------
```

## Architecture

```
msds_lookup.py
  +-- CacheManager          # JSON file cache (~/.claude/msds_cache/)
  +-- _fetch_json()          # HTTP client with retry
  +-- search_by_name()       # PubChem name search
  +-- search_by_cas()        # PubChem CAS search
  +-- _parse_compound()      # JSON response parser
  +-- get_ghs_info()         # GHS classification fetcher
  +-- classify_hazard()      # 3-level hazard classifier
  +-- lookup_chemical()      # Main entry point
  +-- lookup_batch()         # Batch processing
  +-- format_result()        # Display formatter
  +-- format_summary_table() # Table formatter
  +-- main()                 # CLI entry point
```

## API Endpoints Used

| Endpoint | Purpose |
|----------|---------|
| `PUG REST /compound/name/{name}/JSON` | Compound search by name |
| `PUG View /data/compound/{cid}/JSON?heading=GHS+Classification` | GHS hazard data |

Rate limit: PubChem allows ~5 requests/second. Batch mode includes 300ms delay between requests.

## Error Handling

- **API timeout**: 5-second timeout with 2 retries (1s delay between retries)
- **Compound not found**: Returns `{"error": "Compound not found: {query}"}`
- **JSON parse error**: Logged and returns None
- **Cache I/O error**: Logged, continues without cache
- **Network error**: Returns partial result with error field

## Limitations

- Depends on PubChem data: not all chemicals may be found
- GHS classification is keyword-based: may differ from actual SOP/safety documents
- Reference only: official MSDS documents must always be consulted
- Network required: only cached data available offline

## Related Skills

- **hypothesis-generation**: Automatic safety information integration during experiment design
- **md-task-builder**: Automatically adds safety information section to experiment protocols

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-03-13 | Initial release: PubChem API, GHS classification, caching |
