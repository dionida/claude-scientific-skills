#!/usr/bin/env python3
"""
MSDS Lookup Skill - PubChem API 기반 화학물질 안전정보 조회

PubChem REST API를 사용하여 화학물질의 MSDS(Material Safety Data Sheet) 정보를
조회하고, 위험도를 자동 분류합니다.

사용법:
    python msds_lookup.py                    # 기본 데모 (3개 화학물질)
    python msds_lookup.py --name acetonitrile
    python msds_lookup.py --cas 75-05-8
    python msds_lookup.py --batch "ethanol,acetonitrile,sodium hydroxide"
"""

import sys
import io
import os
import json
import time
import hashlib
import argparse
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from urllib.parse import quote

# Windows cp949 stdout fix
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────

PUBCHEM_BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
PUBCHEM_COMPOUND = f"{PUBCHEM_BASE}/compound"
CACHE_DIR = Path.home() / ".claude" / "msds_cache"
REQUEST_TIMEOUT = 5  # seconds
MAX_RETRIES = 2
RETRY_DELAY = 1.0  # seconds

# GHS hazard keywords for classification
HAZARD_KEYWORDS_HIGH = [
    "fatal", "toxic", "acute toxicity", "carcinogen", "mutagen",
    "reproductive toxicity", "danger", "poison", "flammable gas",
    "explosive", "oxidizing", "self-reactive", "pyrophoric",
    "organic peroxide", "corrosive to metals",
]

HAZARD_KEYWORDS_MEDIUM = [
    "harmful", "irritant", "sensitizer", "narcotic",
    "corrosive", "flammable", "combustible", "oxidizer",
    "warning", "skin corrosion", "eye damage", "respiratory",
    "specific target organ",
]

HAZARD_KEYWORDS_LOW = [
    "not classified", "no hazard", "generally recognized as safe",
    "gras", "food additive", "nutrient",
]


# ──────────────────────────────────────────────
# Cache Manager
# ──────────────────────────────────────────────

class CacheManager:
    """JSON file-based cache for PubChem API responses."""

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key(self, identifier: str) -> str:
        return hashlib.md5(identifier.lower().encode()).hexdigest()

    def _path(self, identifier: str) -> Path:
        return self.cache_dir / f"{self._key(identifier)}.json"

    def get(self, identifier: str) -> Optional[Dict[str, Any]]:
        path = self._path(identifier)
        if not path.exists():
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Cache expiry: 30 days
            if time.time() - data.get("_cached_at", 0) > 30 * 86400:
                path.unlink(missing_ok=True)
                return None
            return data
        except (json.JSONDecodeError, OSError):
            path.unlink(missing_ok=True)
            return None

    def put(self, identifier: str, data: Dict[str, Any]) -> None:
        data["_cached_at"] = time.time()
        path = self._path(identifier)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except OSError as e:
            logger.warning("Cache write failed: %s", e)

    def clear(self) -> int:
        count = 0
        for f in self.cache_dir.glob("*.json"):
            f.unlink(missing_ok=True)
            count += 1
        return count


# ──────────────────────────────────────────────
# PubChem API Client
# ──────────────────────────────────────────────

def _fetch_json(url: str) -> Optional[Dict[str, Any]]:
    """Fetch JSON from URL with retry logic."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            req = Request(url, headers={"Accept": "application/json"})
            with urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (URLError, HTTPError) as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                continue
            logger.error("API request failed after %d attempts: %s", MAX_RETRIES + 1, e)
            return None
        except json.JSONDecodeError as e:
            logger.error("JSON parse error: %s", e)
            return None
    return None


def search_by_name(name: str) -> Optional[Dict[str, Any]]:
    """Search PubChem compound by name."""
    encoded = quote(name.strip())
    url = f"{PUBCHEM_COMPOUND}/name/{encoded}/JSON"
    data = _fetch_json(url)
    if data and "PC_Compounds" in data:
        compounds = data["PC_Compounds"]
        if compounds:
            return _parse_compound(compounds[0], name)
    return None


def search_by_cas(cas: str) -> Optional[Dict[str, Any]]:
    """Search PubChem compound by CAS number."""
    encoded = quote(cas.strip())
    url = f"{PUBCHEM_COMPOUND}/name/{encoded}/JSON"
    data = _fetch_json(url)
    if data and "PC_Compounds" in data:
        compounds = data["PC_Compounds"]
        if compounds:
            return _parse_compound(compounds[0], cas)
    return None


def _parse_compound(compound: Dict, query: str) -> Dict[str, Any]:
    """Parse PubChem compound JSON into structured data."""
    cid = compound.get("id", {}).get("id", {}).get("cid", "unknown")
    props = {}
    for prop in compound.get("props", []):
        urn = prop.get("urn", {})
        label = urn.get("label", "")
        name = urn.get("name", "")
        value = prop.get("value", {})

        val = (
            value.get("sval")
            or value.get("ival")
            or value.get("fval")
            or value.get("binary")
        )

        key = f"{label}_{name}" if name else label
        if val is not None:
            props[key] = val

    molecular_formula = props.get("Molecular Formula", "")
    molecular_weight = props.get("Molecular Weight", "")
    iupac_name = props.get("IUPAC Name_Preferred", "") or props.get("IUPAC Name_Traditional", "")

    return {
        "query": query,
        "cid": cid,
        "iupac_name": iupac_name,
        "molecular_formula": molecular_formula,
        "molecular_weight": molecular_weight,
        "properties": props,
    }


def get_ghs_info(cid: int) -> Dict[str, Any]:
    """Fetch GHS hazard information for a compound."""
    url = (
        f"https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/{cid}"
        f"/JSON?heading=GHS+Classification"
    )
    data = _fetch_json(url)
    if not data:
        return {"ghs_available": False, "hazard_statements": [], "pictograms": []}

    hazard_statements = []
    pictograms = []
    signal_word = ""

    def _extract_strings(section: Dict) -> List[str]:
        """Extract all StringWithMarkup strings from a section."""
        texts = []
        for info in section.get("Information", []):
            val = info.get("Value", {})
            for sv in val.get("StringWithMarkup", []):
                txt = sv.get("String", "").strip()
                if txt:
                    texts.append(txt)
        return texts

    def _walk_sections(sections: List[Dict]) -> None:
        """Recursively walk section tree to find GHS data."""
        nonlocal signal_word
        for section in sections:
            heading = section.get("TOCHeading", "")

            if "Pictogram" in heading:
                pictograms.extend(_extract_strings(section))
            elif heading == "GHS Classification" or "Hazard" in heading:
                # Extract all text from this section's Information
                for txt in _extract_strings(section):
                    # Signal words: "Danger" or "Warning"
                    if txt.strip() in ("Danger", "Warning"):
                        if not signal_word or txt.strip() == "Danger":
                            signal_word = txt.strip()
                    # H-statements (e.g., "H225: ...")
                    elif txt.startswith("H") and ":" in txt[:6]:
                        if txt not in hazard_statements:
                            hazard_statements.append(txt)

            # Recurse into sub-sections
            sub = section.get("Section", [])
            if sub:
                _walk_sections(sub)

    try:
        record = data.get("Record", {})
        sections = record.get("Section", [])
        _walk_sections(sections)
    except (KeyError, TypeError, IndexError):
        pass

    return {
        "ghs_available": bool(hazard_statements or signal_word),
        "hazard_statements": hazard_statements,
        "pictograms": pictograms,
        "signal_word": signal_word,
    }


# ──────────────────────────────────────────────
# Hazard Classification
# ──────────────────────────────────────────────

def classify_hazard(ghs_info: Dict[str, Any]) -> Dict[str, Any]:
    """Classify hazard level based on GHS information.

    Returns:
        Dict with keys: level ("HIGH"/"MEDIUM"/"LOW"/"UNKNOWN"),
        color, emoji, reason
    """
    if not ghs_info.get("ghs_available"):
        return {
            "level": "UNKNOWN",
            "color": "gray",
            "emoji": "?",
            "reason": "No GHS data available",
        }

    all_text = " ".join(ghs_info.get("hazard_statements", [])).lower()
    signal = ghs_info.get("signal_word", "").lower()

    # Check HIGH
    if signal == "danger":
        return {
            "level": "HIGH",
            "color": "red",
            "emoji": "[HIGH]",
            "reason": f"Signal word: Danger. {_find_matching_keywords(all_text, HAZARD_KEYWORDS_HIGH)}",
        }
    for kw in HAZARD_KEYWORDS_HIGH:
        if kw in all_text:
            return {
                "level": "HIGH",
                "color": "red",
                "emoji": "[HIGH]",
                "reason": f"Hazard keyword: {kw}",
            }

    # Check MEDIUM
    if signal == "warning":
        return {
            "level": "MEDIUM",
            "color": "yellow",
            "emoji": "[MEDIUM]",
            "reason": f"Signal word: Warning. {_find_matching_keywords(all_text, HAZARD_KEYWORDS_MEDIUM)}",
        }
    for kw in HAZARD_KEYWORDS_MEDIUM:
        if kw in all_text:
            return {
                "level": "MEDIUM",
                "color": "yellow",
                "emoji": "[MEDIUM]",
                "reason": f"Hazard keyword: {kw}",
            }

    # Default LOW
    return {
        "level": "LOW",
        "color": "green",
        "emoji": "[LOW]",
        "reason": "No significant hazard keywords found",
    }


def _find_matching_keywords(text: str, keywords: List[str]) -> str:
    """Find matching hazard keywords in text."""
    matches = [kw for kw in keywords if kw in text]
    if matches:
        return f"Matched: {', '.join(matches[:3])}"
    return ""


# ──────────────────────────────────────────────
# Main Lookup Function
# ──────────────────────────────────────────────

def lookup_chemical(
    name: Optional[str] = None,
    cas: Optional[str] = None,
    use_cache: bool = True,
) -> Dict[str, Any]:
    """Look up a chemical by name or CAS number.

    Args:
        name: Chemical name (e.g., "acetonitrile")
        cas: CAS registry number (e.g., "75-05-8")
        use_cache: Whether to use cached results

    Returns:
        Dict with compound info, GHS data, and hazard classification
    """
    if not name and not cas:
        return {"error": "Provide either name or cas parameter"}

    identifier = name or cas
    cache = CacheManager()

    # Check cache
    if use_cache:
        cached = cache.get(identifier)
        if cached:
            cached["_from_cache"] = True
            return cached

    # Search PubChem
    if cas:
        compound = search_by_cas(cas)
    else:
        compound = search_by_name(name)

    if not compound:
        return {
            "query": identifier,
            "error": f"Compound not found: {identifier}",
            "hazard": {"level": "UNKNOWN", "reason": "Not found in PubChem"},
        }

    # Get GHS info
    cid = compound.get("cid")
    ghs_info = {}
    if cid and cid != "unknown":
        ghs_info = get_ghs_info(cid)

    # Classify hazard
    hazard = classify_hazard(ghs_info)

    result = {
        "query": identifier,
        "cid": compound.get("cid"),
        "iupac_name": compound.get("iupac_name", ""),
        "molecular_formula": compound.get("molecular_formula", ""),
        "molecular_weight": compound.get("molecular_weight", ""),
        "ghs": ghs_info,
        "hazard": hazard,
        "_from_cache": False,
    }

    # Save to cache
    if use_cache:
        cache.put(identifier, result)

    return result


def lookup_batch(chemicals: List[str], use_cache: bool = True) -> List[Dict[str, Any]]:
    """Look up multiple chemicals.

    Args:
        chemicals: List of chemical names
        use_cache: Whether to use cached results

    Returns:
        List of lookup results
    """
    results = []
    for chem in chemicals:
        result = lookup_chemical(name=chem.strip(), use_cache=use_cache)
        results.append(result)
        # Rate limiting: PubChem allows 5 requests/second
        time.sleep(0.3)
    return results


def format_result(result: Dict[str, Any]) -> str:
    """Format a single lookup result for display."""
    if "error" in result and "cid" not in result:
        return f"  [{result.get('query', '?')}] ERROR: {result['error']}"

    hazard = result.get("hazard", {})
    level = hazard.get("level", "UNKNOWN")
    emoji = hazard.get("emoji", "?")

    lines = [
        f"  {result.get('query', '?')} {emoji}",
        f"    IUPAC: {result.get('iupac_name', 'N/A')}",
        f"    Formula: {result.get('molecular_formula', 'N/A')}",
        f"    MW: {result.get('molecular_weight', 'N/A')} g/mol",
        f"    Hazard: {level} - {hazard.get('reason', '')}",
    ]

    ghs = result.get("ghs", {})
    statements = ghs.get("hazard_statements", [])
    if statements:
        lines.append(f"    GHS Statements ({len(statements)}):")
        for stmt in statements[:5]:
            lines.append(f"      - {stmt}")
        if len(statements) > 5:
            lines.append(f"      ... and {len(statements) - 5} more")

    if result.get("_from_cache"):
        lines.append("    (from cache)")

    return "\n".join(lines)


def format_summary_table(results: List[Dict[str, Any]]) -> str:
    """Format results as a summary table."""
    lines = ["", "  Summary Table:", "  " + "-" * 60]
    lines.append(f"  {'Chemical':<25} {'Hazard':<10} {'Formula':<15} {'MW'}")
    lines.append("  " + "-" * 60)

    for r in results:
        name = r.get("query", "?")[:24]
        hazard = r.get("hazard", {}).get("level", "?")
        formula = str(r.get("molecular_formula", "N/A"))[:14]
        mw = str(r.get("molecular_weight", "N/A"))
        lines.append(f"  {name:<25} {hazard:<10} {formula:<15} {mw}")

    lines.append("  " + "-" * 60)
    return "\n".join(lines)


# ──────────────────────────────────────────────
# CLI Entry Point
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="MSDS Lookup - PubChem API chemical safety information"
    )
    parser.add_argument("--name", type=str, help="Chemical name to search")
    parser.add_argument("--cas", type=str, help="CAS registry number to search")
    parser.add_argument("--batch", type=str, help="Comma-separated chemical names")
    parser.add_argument("--no-cache", action="store_true", help="Skip cache")
    parser.add_argument("--clear-cache", action="store_true", help="Clear all cache")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.WARNING)

    use_cache = not args.no_cache

    if args.clear_cache:
        cache = CacheManager()
        count = cache.clear()
        print(f"Cleared {count} cached entries.")
        return

    if args.name:
        result = lookup_chemical(name=args.name, use_cache=use_cache)
        print(format_result(result))
        return

    if args.cas:
        result = lookup_chemical(cas=args.cas, use_cache=use_cache)
        print(format_result(result))
        return

    if args.batch:
        chemicals = [c.strip() for c in args.batch.split(",")]
        results = lookup_batch(chemicals, use_cache=use_cache)
        for r in results:
            print(format_result(r))
            print()
        print(format_summary_table(results))
        return

    # Default demo: 3 chemicals
    print("MSDS Lookup Demo - 3 chemicals")
    print("=" * 50)

    demo_chemicals = ["ethanol", "acetonitrile", "sodium hydroxide"]
    results = lookup_batch(demo_chemicals, use_cache=use_cache)

    for r in results:
        print(format_result(r))
        print()

    print(format_summary_table(results))
    print()
    print("Done. Use --help for more options.")


if __name__ == "__main__":
    main()
