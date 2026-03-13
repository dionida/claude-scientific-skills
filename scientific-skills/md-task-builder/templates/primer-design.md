# Task: Primer Design

> **How to use**: Attach this file to [claude.ai](https://claude.ai), fill in the input sections below, and send.
> Claude will execute Python to design primers and generate a SnapGene `.dna` file.

---

## Mode — check ONE or BOTH

- [ ] **SDM** — amino acid substitution (iPCR back-to-back mutagenesis)
- [ ] **RE Cloning** — restriction enzyme cloning into expression vector

---

## Common Input

### Template DNA Sequence

```
ATGAAAGCAATTTTCGTACTGAAAGGTTTTGTTGGTTTTCTTGCATTTATAATGTATCGT
TTATTTAATCTGTTTAAAATGGTATCAAATCGTAAAGGTATTGAAAGTTCTTTAGGTGGT
ACAGTTATGGCTTCAGCAATCGGTCGTGGTGTTGGTGCATTTGGTTTTTTAGCAGAACGT
```

> Paste the full CDS starting from ATG. Must contain only A, T, G, C characters.

---

## SDM Input

| Parameter | Value |
|-----------|-------|
| Amino acid position to mutate (1-based) | `42` |
| Current amino acid (1-letter) | `C` |
| New amino acid (1-letter) | `A` |
| Preferred codon (optional) | *(leave blank for automatic E. coli optimal codon)* |
| Target Tm (°C) | `62` |
| Overlap length (nt) | `15` |

---

## RE Cloning Input

| Parameter | Value |
|-----------|-------|
| Gene / protein name | `GDH` |
| Expression vector | `pET-28a(+)` |
| 5′ restriction enzyme | `NdeI` |
| 3′ restriction enzyme | `XhoI` |
| Include start codon (ATG) | `Yes` |
| Include stop codon | `No` |
| Target annealing Tm (°C) | `62` |

---

## Required Outputs

The following three outputs are **ALL mandatory**. Do not omit any of them.

1. **Primer sequences** — full 5′→3′ sequences for F and R primers (including tails)
2. **Tm & QC table** — annealing Tm, GC%, length, QC verdict (PASS / WARNING / FAIL) for each primer
3. **SnapGene `.dna` file** — always generate, no exceptions:
   - SDM: linear template map with F/R primers annotated as `primer_bind` features → `{gene}_{Xaa#Yyy}.dna`
   - RE Cloning: **full circular recombinant plasmid** with all vector features preserved → `{gene}_in_{vector}.dna`

---

---

# Implementation Guide — MANDATORY EXECUTION PROTOCOL

> **Claude MUST follow this protocol exactly, in order, without skipping any step.**
> If any step raises an error or FAIL condition, stop immediately and report the error to the user.
> Do NOT design primers on invalid inputs.

---

## STEP 1 — Parse and validate all inputs (RUN FIRST, before anything else)

```python
import re as _re

GENETIC_CODE = {
    'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L',
    'ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V',
    'TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P',
    'ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A',
    'TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q',
    'AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E',
    'TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R',
    'AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G',
}

RE_RECOGNITION = {
    "NdeI":    "CATATG",  "NcoI":    "CCATGG",  "NheI":    "GCTAGC",
    "BamHI":   "GGATCC",  "EcoRI":   "GAATTC",  "XhoI":    "CTCGAG",
    "NotI":    "GCGGCCGC","HindIII": "AAGCTT",  "SalI":    "GTCGAC",
    "KpnI":    "GGTACC",  "SphI":    "GCATGC",  "SmaI":    "CCCGGG",
    "XbaI":    "TCTAGA",  "SacI":    "GAGCTC",  "SbfI":    "CCTGCAGG",
    "PstI":    "CTGCAG",  "AvaI":    "CYCGRG",  "SpeI":    "ACTAGT",
}

def _clean_seq(seq: str) -> str:
    s = seq.upper().replace(" ", "").replace("\n", "").replace("\r", "")
    bad = set(s) - set("ATGC")
    if bad:
        raise ValueError(f"Template contains non-ATGC characters: {bad}")
    return s


def validate_sdm_inputs(
    template: str,
    aa_position: int,
    current_aa: str,
    new_aa: str,
    preferred_codon: str | None = None,
    overlap_len: int = 18,
    min_flank: int = 18,
) -> str:
    """Validate all SDM inputs. Raises ValueError on any error. Returns cleaned template."""
    seq = _clean_seq(template)
    if len(seq) < 30:
        raise ValueError(f"Template too short ({len(seq)} nt). Need at least 30 nt.")
    if aa_position < 1:
        raise ValueError(f"aa_position must be >= 1, got {aa_position}.")
    codon_start = (aa_position - 1) * 3
    if codon_start + 3 > len(seq):
        raise ValueError(
            f"aa_position {aa_position} is out of range "
            f"(template encodes {len(seq)//3} amino acids)."
        )
    old_codon = seq[codon_start:codon_start + 3]
    translated = GENETIC_CODE.get(old_codon)
    if translated is None:
        raise ValueError(f"Codon at position {aa_position} is '{old_codon}' — not a valid codon.")
    if translated != current_aa.upper():
        raise ValueError(
            f"Codon mismatch: position {aa_position} encodes '{translated}' "
            f"(codon '{old_codon}'), but current_aa='{current_aa}' was specified."
        )
    if preferred_codon:
        pc = preferred_codon.upper()
        if len(pc) != 3 or set(pc) - set("ATGC"):
            raise ValueError(f"preferred_codon '{preferred_codon}' is not a valid 3-nt codon.")
        encoded = GENETIC_CODE.get(pc)
        if encoded is None:
            raise ValueError(f"preferred_codon '{pc}' is not in the genetic code.")
        if encoded != new_aa.upper():
            raise ValueError(
                f"preferred_codon '{pc}' encodes '{encoded}', not '{new_aa}'."
            )
    k1 = (overlap_len - 3) // 2
    k2 = overlap_len - 3 - k1
    if codon_start - k1 < 0:
        raise ValueError(
            f"Not enough upstream sequence for overlap (need {k1} nt before codon, "
            f"only {codon_start} nt available)."
        )
    if codon_start + 3 + k2 + min_flank > len(seq):
        raise ValueError(
            f"Not enough downstream sequence for overlap + annealing region "
            f"(need {k2 + min_flank} nt after codon, only {len(seq) - codon_start - 3} nt available)."
        )
    print(f"[OK] SDM validation passed. Codon: {old_codon} ({current_aa}) → {new_aa}")
    return seq


def find_re_sites_in_insert(insert_seq: str, enzyme_name: str) -> list[int]:
    """Return 0-based positions of enzyme recognition site within insert_seq."""
    site = RE_RECOGNITION.get(enzyme_name)
    if not site:
        return []
    seq = insert_seq.upper()
    positions = [m.start() for m in _re.finditer(site, seq)]
    return positions


def validate_re_inputs(
    insert_seq: str,
    re_5prime: str,
    re_3prime: str,
) -> tuple[str, list[str]]:
    """
    Validate RE cloning inputs.
    Returns (cleaned_seq, warnings).
    Raises ValueError on hard errors.
    warnings is a list of pre-scan RE conflict messages.
    """
    seq = _clean_seq(insert_seq)
    if len(seq) < 18:
        raise ValueError(f"Insert CDS too short ({len(seq)} nt). Must be >= 18 nt.")
    if re_5prime not in RE_RECOGNITION:
        raise ValueError(f"Unknown 5' enzyme '{re_5prime}'. Add its site to RE_RECOGNITION.")
    if re_3prime not in RE_RECOGNITION:
        raise ValueError(f"Unknown 3' enzyme '{re_3prime}'. Add its site to RE_RECOGNITION.")
    if re_5prime == re_3prime:
        raise ValueError("5' and 3' restriction enzymes must be different.")
    warnings_out = []
    for enz in (re_5prime, re_3prime):
        hits = find_re_sites_in_insert(seq, enz)
        if hits:
            warnings_out.append(
                f"WARNING: {enz} site ({RE_RECOGNITION[enz]}) found INSIDE insert "
                f"at position(s) {hits}. Cloning will fail or cut the insert. "
                f"Consider a different enzyme or site-directed mutagenesis to remove the site."
            )
    if warnings_out:
        for w in warnings_out:
            print(w)
    print(f"[OK] RE validation passed. {re_5prime}/{re_3prime}, {len(seq)} bp insert.")
    return seq, warnings_out
```

> **If either validation function raises `ValueError`, print the error and STOP.**
> Do not proceed to primer design with invalid inputs.

---

## STEP 2 — Design primers

### Tm calculation

```
Basic formula:  Tm = 64.9 + 41 * (GC_count - 16.4) / length
Short oligos (< 14 nt): Tm = 2*(A+T) + 4*(G+C)
Annealing region only — do NOT include tail/RE-site in Tm calculation.
```

### E. coli preferred codons (K-12)

```python
ECOLI_PREFERRED_CODONS = {
    'A':'GCG','R':'CGT','N':'AAC','D':'GAT','C':'TGC','Q':'CAG','E':'GAA',
    'G':'GGT','H':'CAT','I':'ATT','L':'CTG','K':'AAA','M':'ATG','F':'TTT',
    'P':'CCG','S':'AGC','T':'ACC','W':'TGG','Y':'TAT','V':'GTT','*':'TAA',
}
```

### SDM — iPCR back-to-back design

```
1. Locate target codon at (aa_position - 1) * 3 in template (0-based).
2. Select new codon: use preferred_codon if given, else ECOLI_PREFERRED_CODONS[new_aa].
3. F primer: [overlap_tail][new_codon][annealing downstream], strand=forward, Tm >= 58 C.
4. R primer: RC([annealing upstream][overlap_tail]), strand=reverse, Tm >= 58 C.
5. Primers face AWAY from each other (back-to-back). F starts at new codon, R ends before it.
6. overlap_tail length = overlap_len // 2 each side (symmetric).
7. Verify: RC(F_overlap) == R_overlap. Fail if not identical.
```

### RE Cloning — primer structure

```
F: 5'-[GCGC padding]-[RE5 recognition site]-[frame-adjust nt]-[~20 nt gene start annealing]-3'
R: 5'-[GCGC padding]-[RE3 recognition site]-[RC of ~20 nt gene end annealing]-3'

Protection bases before RE site:
  6-cutter → 4 bp (e.g. GCGC)
  8-cutter → 6 bp (e.g. GCGCGC)

NdeI (CATATG) and NcoI (CCATGG) contain ATG — provide start codon directly.
Frame-adjust: insert 0-3 nt between RE site and gene start to maintain reading frame.

Tm calculated from annealing region only (exclude padding + RE site from Tm).
```

---

## STEP 3 — QC check

```
PASS:    55–68 °C, 3′ ends G or C, no homopolymer run ≥ 4
WARNING: 50–54 °C or 68–72 °C, or 3′ ends A or T
FAIL:    < 50 °C or > 72 °C, or 3′ run of AAAA / TTTT
```

> If any primer is FAIL, redesign with adjusted annealing length before continuing to STEP 4.

---

## STEP 4 — Print output table (MANDATORY)

Print a summary table with **all** of the following for each primer:

```
Primer   Sequence (5'→3')          Length   Tm(ann)   GC%    QC
──────   ───────────────────────   ──────   ───────   ────   ────
F_GDH    GCGCCATATG...             30 nt    62.3°C    52%    PASS
R_GDH    GCGCCTCGAG...             29 nt    61.8°C    55%    PASS
```

Also print: overlap check (SDM) or reading frame check (RE Cloning).

---

## STEP 5 — Generate SnapGene `.dna` file (MANDATORY, NO EXCEPTIONS)

> **This step is NEVER optional. Always execute the .dna file generation code.**
> A response without a generated `.dna` file is incomplete and incorrect.

### 5a — SnapGene binary writer (define before use)

```python
import struct, xml.etree.ElementTree as ET
from pathlib import Path

def rc(seq: str) -> str:
    return seq.upper().translate(str.maketrans("ATGC", "TACG"))[::-1]

def _write_block(btype: int, data: bytes) -> bytes:
    return struct.pack("B", btype) + struct.pack(">I", len(data)) + data

def _cookie() -> bytes:
    return _write_block(9, b"SnapGene\x00\x01" + struct.pack(">HH", 1, 14))

def _seq_block(seq: str, circular: bool = True) -> bytes:
    flag = 0x01 if circular else 0x00
    return _write_block(0, struct.pack("B", flag) + seq.upper().encode("ascii"))

def _feat_block(features: list[dict]) -> bytes:
    """
    Feature dict keys:
      name (str), type (str), start (int, 0-based), end (int, 0-based inclusive),
      strand (1=fwd / 2=rev), color ('#rrggbb'),
      translated (bool, optional), translation (str, optional),
      qualifiers (list of (name, value) tuples, optional)
    """
    root = ET.Element("Features")
    for i, f in enumerate(features):
        attrs = {
            "recentID": str(i),
            "name": f["name"],
            "type": f.get("type", "misc_feature"),
            "allowSegmentOverlaps": "0",
            "consecutiveTranslationNumbering": "1",
            "directionality": str(f.get("strand", 1)),
        }
        if f.get("translated"):
            prot = f.get("translation", "").replace("*", "")
            attrs["translationMW"] = f"{len(prot) * 110:.2f}"
            attrs["readingFrame"] = "-1" if f.get("strand") == 2 else "1"
            if f.get("strand") == 2:
                attrs["swappedSegmentNumbering"] = "1"
        fe = ET.SubElement(root, "Feature", attrs)
        seg_attrs = {"range": f"{f['start']+1}-{f['end']+1}", "type": "standard"}
        if "color" in f:
            seg_attrs["color"] = f["color"]
        if f.get("translated"):
            seg_attrs["translated"] = "1"
        ET.SubElement(fe, "Segment", seg_attrs)
        def q(name, text=None, intval=None):
            e = ET.SubElement(fe, "Q", {"name": name})
            if text is not None:
                ET.SubElement(e, "V", {"text": text})
            elif intval is not None:
                ET.SubElement(e, "V", {"int": str(intval)})
        q("label", text=f["name"])
        if f.get("translated"):
            q("codon_start", intval=1)
            q("transl_table", intval=1)
            prot = f.get("translation", "").rstrip("*")
            if prot:
                q("translation", text=prot)
        for qn, qv in f.get("qualifiers", []):
            q(qn, text=qv)
    return _write_block(10, ET.tostring(root, encoding="unicode").encode("utf-8"))

def write_dna(seq: str, features: list[dict], output_path: str, circular: bool = True):
    Path(output_path).write_bytes(_cookie() + _seq_block(seq, circular) + _feat_block(features))
    print(f"[OK] {output_path}  ({len(seq):,} bp, {'circular' if circular else 'linear'}, "
          f"{len(features)} features)")
```

### 5b — SDM output

```python
# Annotate both primers as primer_bind features on the linear template map.
# Output: {gene}_{Xaa#Yyy}.dna  (e.g. GDH_C42A.dna)

seq = template_seq.upper()
features = []

f_bind = f_primer.upper()          # full F primer (overlap + annealing)
idx = seq.find(f_bind)
if idx >= 0:
    features.append({
        "name": f"F_{gene_name}", "type": "primer_bind",
        "start": idx, "end": idx + len(f_bind) - 1,
        "strand": 1, "color": "#42a5f5",
        "qualifiers": [("note", f_primer)],
    })

r_rc = rc(r_primer)                 # RC of full R primer → forward-strand position
idx = seq.find(r_rc)
if idx >= 0:
    features.append({
        "name": f"R_{gene_name}", "type": "primer_bind",
        "start": idx, "end": idx + len(r_rc) - 1,
        "strand": 2, "color": "#42a5f5",
        "qualifiers": [("note", r_primer)],
    })

write_dna(seq, features, f"{gene_name}_{current_aa}{aa_position}{new_aa}.dna", circular=False)
```

### 5c — RE Cloning output — in-silico ligation into full circular plasmid

> #### MANDATORY RULE — Vector sequence acquisition
>
> When a vector is specified, you **MUST** obtain its complete sequence and create a
> **full circular recombinant plasmid** `.dna` file. Follow this priority order:
>
> **Priority 1 — Training knowledge** (preferred, fastest):
> You know the complete sequences of pET-28a(+), pET-21a(+), pET-22b(+), pET-DUET-1,
> pMAL-c2X, pGEX-6P-1, pCold-I, and many other common vectors.
> Hardcode the sequence as a string constant in `KNOWN_VECTORS`. Also reconstruct all
> standard feature annotations (T7 promoter, T7 terminator, lacI, f1 ori, ColE1 ori,
> KanR/AmpR CDS, His-tag, etc.) as feature dicts with correct 0-based coordinates.
>
> **Priority 2 — Addgene download** (if not in training knowledge):
> Use `fetch_addgene_sequence(addgene_id)` from VECTOR_REGISTRY.
>
> **Priority 3 — NCBI Entrez** (fallback):
> Use `fetch_ncbi_accession(accession)` or `fetch_ncbi_eutils(search_term)` — no biopython required.
>
> **Priority 4 — PCR product only** (last resort, explicit warning required):
> Only if all three above fail. Print a prominent warning telling the user to supply the
> vector `.dna` file. A PCR product is a degraded output — report it as incomplete.
>
> **Never silently skip the circular plasmid step.**
> **Never generate only a PCR product without attempting all three sequence sources.**

```python
import requests

def parse_genbank(gb_text: str) -> tuple[str, list[dict]]:
    """Parse GenBank format. Returns (sequence_uppercase, features_list)."""
    FEATURE_COLORS = {
        "CDS": "#66bb6a", "promoter": "#ff7043", "terminator": "#ff7043",
        "rep_origin": "#ffa726", "primer_bind": "#42a5f5",
        "misc_feature": "#b0bec5", "gene": "#80cbc4", "regulatory": "#ce93d8",
    }
    seq = ""
    features = []
    in_origin = in_features = False
    current_feat = current_key = None

    def flush():
        nonlocal current_feat, current_key
        if current_feat:
            features.append(current_feat)
        current_feat = current_key = None

    for line in gb_text.splitlines():
        if line.startswith("ORIGIN"):
            in_origin, in_features = True, False
            flush(); continue
        if line.startswith("//"):
            flush(); break
        if in_origin:
            seq += _re.sub(r'[^atgcATGC]', '', line); continue
        if line.startswith("FEATURES"):
            in_features = True; continue
        if not in_features:
            continue
        if len(line) > 5 and line[5] != ' ' and line[5:21].strip():
            flush()
            parts = line.strip().split()
            if len(parts) >= 2:
                ftype, loc = parts[0], parts[1]
                strand = 2 if "complement" in loc else 1
                nums = _re.findall(r'\d+', _re.sub(r'[^0-9.]', '', loc))
                if nums:
                    current_feat = {
                        "name": ftype, "type": ftype,
                        "start": int(nums[0]) - 1, "end": int(nums[-1]) - 1,
                        "strand": strand,
                        "color": FEATURE_COLORS.get(ftype, "#b0bec5"),
                        "qualifiers": [],
                    }
            continue
        if current_feat and line.startswith("                     /"):
            qual = line.strip()[1:]
            if "=" in qual:
                current_key, val = qual.split("=", 1)
                val = val.strip('"')
                current_feat["qualifiers"].append((current_key, val))
                if current_key in ("label", "gene", "product", "note"):
                    if current_feat["name"] in (current_feat["type"], ""):
                        current_feat["name"] = val[:40]
                if current_key == "color":
                    current_feat["color"] = val
            elif current_key and current_feat["qualifiers"]:
                old = current_feat["qualifiers"][-1][1]
                current_feat["qualifiers"][-1] = (current_key, old + line.strip().strip('"'))

    return seq.upper(), features


def fetch_addgene_sequence(addgene_id: int) -> tuple[str, list[dict]] | tuple[None, None]:
    """Download GenBank from Addgene with browser-like headers. Returns (seq, features) or (None, None)."""
    import re as _re2
    _HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": "https://www.addgene.org/",
        "DNT": "1",
    }
    url = f"https://www.addgene.org/{addgene_id}/sequences/"
    try:
        r = requests.get(url, headers=_HEADERS, timeout=20)
        gb_links = _re2.findall(r'href="([^"]+\.gb[^"]*)"', r.text)
        if gb_links:
            gb_url = gb_links[0]
            if not gb_url.startswith("http"):
                gb_url = "https://www.addgene.org" + gb_url
            gb_r = requests.get(gb_url, headers=_HEADERS, timeout=20)
            seq, feats = parse_genbank(gb_r.text)
            if seq and len(seq) > 1000:
                print(f"[OK] Downloaded {addgene_id} from Addgene ({len(seq):,} bp, {len(feats)} features)")
                return seq, feats
    except Exception as e:
        print(f"[WARN] Addgene download failed: {e}")
    return None, None


def fetch_ncbi_eutils(search_term: str) -> tuple[str, list[dict]] | tuple[None, None]:
    """
    Download GenBank from NCBI using eutils REST API — NO biopython required.
    Searches NCBI nucleotide database by text term, then fetches the top hit.
    """
    try:
        from urllib.parse import quote
        # Step 1: esearch — find UID for the vector
        search_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            f"?db=nuccore&term={quote(search_term)}&retmode=json&retmax=1"
        )
        sr = requests.get(search_url, timeout=15)
        ids = sr.json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            print(f"[WARN] NCBI esearch found no results for '{search_term}'")
            return None, None
        # Step 2: efetch — download GenBank record
        fetch_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=nuccore&id={ids[0]}&rettype=gb&retmode=text"
        )
        fr = requests.get(fetch_url, timeout=30)
        seq, feats = parse_genbank(fr.text)
        if seq and len(seq) > 1000:
            print(f"[OK] Downloaded '{search_term}' from NCBI ({len(seq):,} bp, {len(feats)} features)")
            return seq, feats
    except Exception as e:
        print(f"[WARN] NCBI eutils failed for '{search_term}': {e}")
    return None, None


def fetch_ncbi_accession(accession: str) -> tuple[str, list[dict]] | tuple[None, None]:
    """Download GenBank from NCBI by direct accession — NO biopython required."""
    try:
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=nuccore&id={accession}&rettype=gb&retmode=text"
        )
        r = requests.get(url, timeout=30)
        seq, feats = parse_genbank(r.text)
        if seq and len(seq) > 1000:
            print(f"[OK] Downloaded {accession} from NCBI ({len(seq):,} bp, {len(feats)} features)")
            return seq, feats
    except Exception as e:
        print(f"[WARN] NCBI accession fetch failed for {accession}: {e}")
    return None, None


VECTOR_REGISTRY = {
    "pET-28a(+)": {
        "addgene_id": 26094, "size_bp": 5369,
        "mcs_re_order": ["NdeI","NheI","BamHI","EcoRI","SacI","SalI","HindIII","NotI","XhoI"],
        "n_term_tags": {"NdeI":"His6+T7tag","NheI":"His6+T7tag","NcoI":"His6"},
        "c_term_tags": {"XhoI":"His6","NotI":"His6"},
    },
    "pET-21a(+)": {
        "addgene_id": 69740, "size_bp": 5443,
        "mcs_re_order": ["NdeI","NheI","BamHI","EcoRI","SacI","SalI","HindIII","NotI","XhoI"],
        "n_term_tags": {"NdeI":None,"NheI":None},
        "c_term_tags": {"XhoI":"His6","NotI":"His6"},
    },
    "pET-22b(+)": {
        "addgene_id": 69744, "size_bp": 5493,
        "mcs_re_order": ["NdeI","NheI","BamHI","EcoRI","SalI","HindIII","NotI","XhoI"],
        "n_term_tags": {"NdeI":"pelB+His6","NcoI":"pelB+His6"},
        "c_term_tags": {"XhoI":"His6","NotI":"His6"},
    },
    "pET-DUET-1": {
        "addgene_id": 27150, "size_bp": 5420,
        "mcs_re_order": ["EcoRI","SacI","SalI","HindIII","NotI","XhoI"],
        "n_term_tags": {"EcoRI":"His6"},
        "c_term_tags": {"XhoI":None,"NotI":None},
    },
    "pMAL-c2X": {
        "addgene_id": 75300, "size_bp": 6646,
        "mcs_re_order": ["EcoRI","SalI","SbfI","BamHI","SmaI","XbaI","SacI","HindIII"],
        "n_term_tags": {"EcoRI":"MBP+factor Xa"},
        "c_term_tags": {},
    },
    "pGEX-6P-1": {
        "addgene_id": 27106, "size_bp": 4984,
        "mcs_re_order": ["BamHI","SmaI","SalI","NotI","XhoI"],
        "n_term_tags": {"BamHI":"GST+PreScission"},
        "c_term_tags": {},
    },
    "pCold-I": {
        "addgene_id": None, "size_bp": 4372,
        "mcs_re_order": ["NdeI","SphI","BamHI","SmaI","SalI","EcoRI","XhoI"],
        "n_term_tags": {"NdeI":"His6"},
        "c_term_tags": {},
    },
}


def load_vector(vector_name: str) -> tuple[str, list[dict]] | tuple[None, None]:
    """
    Obtain full vector sequence + all annotated features.
    Returns (seq, features) or (None, None).

    ╔══════════════════════════════════════════════════════════════════╗
    ║  CLAUDE — READ THIS CAREFULLY BEFORE WRITING ANY CODE BELOW     ║
    ║                                                                  ║
    ║  Step 1: Fill KNOWN_VECTORS right now from your training data.   ║
    ║  You KNOW the complete sequences of pET-28a(+), pET-21a(+),     ║
    ║  pET-22b(+), pET-DUET-1, pMAL-c2X, pGEX-6P-1, pCold-I.        ║
    ║                                                                  ║
    ║  For each vector you know, write:                                ║
    ║    KNOWN_VECTORS["pET-28a(+)"] = (                              ║
    ║        "<full 5369 bp sequence as one string>",                  ║
    ║        [list of feature dicts: T7 promoter, T7 terminator,      ║
    ║         lacI, f1 ori, ColE1 ori, KanR CDS, His-tag, RBS, etc.   ║
    ║         each with: name, type, start(0-based), end(0-based      ║
    ║         inclusive), strand(1=fwd/2=rev), color, qualifiers]     ║
    ║    )                                                             ║
    ║                                                                  ║
    ║  DO NOT leave KNOWN_VECTORS empty and fall through to download.  ║
    ║  Downloading WILL FAIL (Addgene blocks bots; biopython may be   ║
    ║  absent). Writing the sequence from training knowledge is        ║
    ║  the ONLY reliable path to a circular plasmid .dna file.        ║
    ╚══════════════════════════════════════════════════════════════════╝
    """
    # ── Priority 1: Claude writes the sequence here from training data ────
    # INSTRUCTION: Write the full sequence string for each vector you know.
    # pET-28a(+) is 5369 bp. pET-21a(+) is 5443 bp. pGEX-6P-1 is 4984 bp.
    # These sequences are in your training data — write them as string literals.
    KNOWN_VECTORS: dict[str, tuple[str, list]] = {
        # Claude: fill this dict before the code runs.
        # Example structure (replace with real sequences):
        #
        # "pET-28a(+)": (
        #     "ATCCGGAT...AGATCT",   # full 5369 bp sequence — write it out
        #     [
        #         {"name":"T7 promoter","type":"promoter","start":370,"end":396,
        #          "strand":2,"color":"#ff7043","qualifiers":[]},
        #         {"name":"His-tag","type":"CDS","start":140,"end":157,
        #          "strand":2,"color":"#84b0dc","qualifiers":[]},
        #         {"name":"KanR","type":"CDS","start":1284,"end":2093,
        #          "strand":2,"color":"#66bb6a","qualifiers":[]},
        #         {"name":"ColE1 ori","type":"rep_origin","start":2668,"end":3456,
        #          "strand":1,"color":"#ffa726","qualifiers":[]},
        #         {"name":"f1 ori","type":"rep_origin","start":3534,"end":3989,
        #          "strand":2,"color":"#ffa726","qualifiers":[]},
        #         {"name":"lacI","type":"CDS","start":4132,"end":5193,
        #          "strand":2,"color":"#80cbc4","qualifiers":[]},
        #         {"name":"T7 terminator","type":"terminator","start":237,"end":284,
        #          "strand":2,"color":"#ff7043","qualifiers":[]},
        #     ]
        # ),
    }

    if vector_name in KNOWN_VECTORS:
        seq, feats = KNOWN_VECTORS[vector_name]
        print(f"[OK] Using training-knowledge sequence for {vector_name} ({len(seq):,} bp)")
        return seq, feats

    # ── Priority 2: Addgene (browser headers) ────────────────────────────
    info = VECTOR_REGISTRY.get(vector_name)
    if info and info.get("addgene_id"):
        seq, feats = fetch_addgene_sequence(info["addgene_id"])
        if seq:
            return seq, feats

    # ── Priority 3: NCBI eutils by text search (no biopython needed) ─────
    NCBI_SEARCH_TERMS = {
        "pET-28a(+)":  "pET-28a Novagen expression vector",
        "pET-21a(+)":  "pET-21a Novagen expression vector",
        "pET-22b(+)":  "pET-22b Novagen expression vector",
        "pET-DUET-1":  "pET-DUET-1 Novagen expression vector",
        "pMAL-c2X":    "pMAL-c2X NEB MBP expression vector",
        "pGEX-6P-1":   "pGEX-6P-1 GE GST expression vector",
        "pCold-I":     "pCold-I Takara cold shock expression vector",
        "pUC19":       "pUC19 cloning vector",
        "pBR322":      "pBR322",
    }
    NCBI_ACCESSIONS = {
        "pUC19": "L09137",
        "pBR322": "J01749",
    }
    # Try direct accession first
    acc = NCBI_ACCESSIONS.get(vector_name)
    if acc:
        seq, feats = fetch_ncbi_accession(acc)
        if seq:
            return seq, feats
    # Try text search
    term = NCBI_SEARCH_TERMS.get(vector_name)
    if term:
        seq, feats = fetch_ncbi_eutils(term)
        if seq:
            return seq, feats

    # ── Priority 4: not found — degraded output ───────────────────────────
    print(
        f"\n[ERROR] Vector '{vector_name}' sequence could not be obtained from any source.\n"
        f"  ✗ KNOWN_VECTORS was empty (Claude did not write the sequence from training data)\n"
        f"  ✗ Addgene download failed (blocked or network error)\n"
        f"  ✗ NCBI eutils search returned no valid sequence\n"
        f"\n  Generating LINEAR PCR product as degraded fallback.\n"
        f"  For a full circular plasmid map, provide the vector .dna file.\n"
    )
    return None, None


def translate(dna: str) -> str:
    return "".join(GENETIC_CODE.get(dna[i:i+3].upper(), "X") for i in range(0, len(dna)-2, 3))


# ── In-silico ligation ────────────────────────────────────────────────────────
re5_recognition = RE_RECOGNITION[re_5prime]
re3_recognition = RE_RECOGNITION[re_3prime]

vec_seq, vec_features = load_vector(vector_name)

if vec_seq:
    v = vec_seq.upper()
    re5_pos = v.find(re5_recognition)
    re3_pos = v.find(re3_recognition)

    if re5_pos == -1:
        raise ValueError(f"{re_5prime} site not found in {vector_name} sequence.")
    if re3_pos == -1:
        raise ValueError(f"{re_3prime} site not found in {vector_name} sequence.")

    # pET vectors: gene on reverse strand → re5_pos > re3_pos
    if re5_pos > re3_pos:
        gap_start = re3_pos + len(re3_recognition)
        gap_end   = re5_pos
        insert_top = rc(insert_seq + ("TAA" if include_stop else ""))
        is_rev = True
    else:
        gap_start = re5_pos + len(re5_recognition)
        gap_end   = re3_pos
        insert_top = insert_seq + ("TAA" if include_stop else "")
        is_rev = False

    new_seq = vec_seq[:gap_start] + insert_top + vec_seq[gap_end:]
    delta = len(insert_top) - (gap_end - gap_start)

    # ── Carry over ALL original vector features, shift coordinates ───────
    # Rule: before gap → unchanged | after gap → shift by delta | overlap → drop
    shifted_vec_features = []
    for f in (vec_features or []):
        fs, fe = f["start"], f["end"]
        if fe < gap_start:
            shifted_vec_features.append(f)
        elif fs >= gap_end:
            sf = dict(f)
            sf["start"] = fs + delta
            sf["end"]   = fe + delta
            shifted_vec_features.append(sf)
        # else: overlaps replaced MCS region → drop

    # ── Annotate inserted gene ────────────────────────────────────────────
    cds_s = gap_start + (3 if (is_rev and include_stop) else 0)
    cds_e = cds_s + len(insert_seq) - 1
    protein = translate(insert_seq).rstrip("*")

    new_features = shifted_vec_features + [
        {"name": gene_name, "type": "CDS",
         "start": cds_s, "end": cds_e,
         "strand": 2 if is_rev else 1,
         "color": "#66bb6a", "translated": True, "translation": protein,
         "qualifiers": [("product", gene_name)]},
    ]
    if f_ann_len:
        new_features.append({
            "name": f"F_{gene_name}", "type": "primer_bind",
            "start": (cds_e - f_ann_len + 1) if is_rev else cds_s,
            "end":   cds_e if is_rev else (cds_s + f_ann_len - 1),
            "strand": 2 if is_rev else 1, "color": "#42a5f5",
            "qualifiers": [("note", f_primer)],
        })
    if r_ann_len:
        new_features.append({
            "name": f"R_{gene_name}", "type": "primer_bind",
            "start": cds_s if is_rev else (cds_e - r_ann_len + 1),
            "end":   (cds_s + r_ann_len - 1) if is_rev else cds_e,
            "strand": 1 if is_rev else 2, "color": "#42a5f5",
            "qualifiers": [("note", r_primer)],
        })

    fname = f"{gene_name}_in_{vector_name.replace('(+)','').replace(' ','')}.dna"
    write_dna(new_seq, new_features, fname, circular=True)

else:
    # ── Fallback: PCR product (DEGRADED — no vector map) ─────────────────
    r_tail_rc = rc(r_tail)
    pcr = f_tail + insert_seq + r_tail_rc
    protein = translate(insert_seq).rstrip("*")
    cds_s, cds_e = len(f_tail), len(f_tail) + len(insert_seq) - 1
    pcr_features = [
        {"name": gene_name, "type": "CDS",
         "start": cds_s, "end": cds_e, "strand": 1,
         "color": "#66bb6a", "translated": True, "translation": protein,
         "qualifiers": [("product", gene_name)]},
        {"name": f"F_{gene_name}", "type": "primer_bind",
         "start": 0, "end": len(f_tail) + f_ann_len - 1,
         "strand": 1, "color": "#42a5f5",
         "qualifiers": [("note", f_primer)]},
        {"name": f"R_{gene_name}", "type": "primer_bind",
         "start": len(pcr) - len(r_tail) - r_ann_len, "end": len(pcr) - 1,
         "strand": 2, "color": "#42a5f5",
         "qualifiers": [("note", r_primer)]},
    ]
    write_dna(pcr, pcr_features, f"{gene_name}_PCR_product.dna", circular=False)
    print("[WARN] Vector sequence unavailable — PCR product (linear) generated instead of full plasmid.")
    print("       Provide the vector .dna file to Claude for a complete circular plasmid map.")
```

---

## Execution checklist (Claude must complete every item)

- [ ] STEP 1: Input validation ran without errors
- [ ] STEP 2: Primers designed (SDM or RE Cloning)
- [ ] STEP 3: QC check — no FAIL primers
- [ ] STEP 4: Primer table printed (sequence, Tm, GC%, QC verdict)
- [ ] STEP 5: `.dna` file generated and confirmed with `[OK]` message
  - SDM → linear template with primer_bind features
  - RE Cloning → **circular recombinant plasmid** with all vector features preserved
