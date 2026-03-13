# Task: Primer Design

> Attach this file to [claude.ai](https://claude.ai) and send. Claude will write and execute Python to design primers and generate a SnapGene `.dna` file.

---

## Mode

- [ ] **SDM** — amino acid substitution (iPCR back-to-back mutagenesis)
- [ ] **RE Cloning** — restriction enzyme cloning primers for expression vector

Fill in both sections if needed.

---

## Common Input

### Template DNA Sequence

```
ATGAAAGCAATTTTCGTACTGAAAGGTTTTGTTGGTTTTCTTGCATTTATAATGTATCGT
TTATTTAATCTGTTTAAAATGGTATCAAATCGTAAAGGTATTGAAAGTTCTTTAGGTGGT
ACAGTTATGGCTTCAGCAATCGGTCGTGGTGTTGGTGCATTTGGTTTTTTAGCAGAACGT
```

> Paste the full CDS starting from ATG.

---

## SDM Input

| Parameter | Value |
|-----------|-------|
| Amino acid position to mutate (1-based) | `42` |
| Current amino acid (1-letter) | `C` |
| New amino acid (1-letter) | `A` |
| Preferred codon | (leave blank for automatic E. coli optimal codon) |
| Target Tm (°C) | `62` |
| Overlap length (nt) | `15` |

---

## RE Cloning Input

| Parameter | Value |
|-----------|-------|
| Gene / protein name | `GDH` |
| Expression vector | `pET-28a(+)` |
| 5' restriction enzyme | `NdeI` |
| 3' restriction enzyme | `XhoI` |
| Include start codon (ATG) | `Yes` |
| Include stop codon | `No` |
| Target annealing Tm (°C) | `62` |

---

## Requested Output

- [x] Primer sequences 5'→3' (Forward / Reverse)
- [x] Tm, GC%, length for each primer
- [x] Overlap complementarity check (SDM) / Reading frame check (RE Cloning)
- [x] QC summary (PASS / WARNING / FAIL)
- [x] **SnapGene .dna file — MANDATORY, always generate**
  - SDM: template map with F/R primers as `primer_bind` features → `{gene}_{Xaa#Yyy}.dna`
  - RE Cloning: in-silico ligation → circular recombinant plasmid → `{gene}_in_{vector}.dna`

---

## Implementation Guide (for Claude)

Design primers using the algorithms below, then **always generate the .dna file at the end**.

### Tm Calculation

```
Basic formula:  Tm = 64.9 + 41 * (GC_count - 16.4) / length
Short oligos (<14 nt): Tm = 2*(A+T) + 4*(G+C)
```

### SDM — iPCR back-to-back design

```
1. Locate target codon at (aa_position - 1) * 3 in template (0-based)
2. F primer: starts at new codon, extends 3' (total 18-25 nt, Tm >= 58 C)
3. R primer: ends just before new codon, extends 5' as reverse complement
4. Both primers face away from each other (back-to-back)
5. 5' overhang: add 15 nt complementary overlap to each primer 5' end (for blunt-end KLD)
6. Verify: RC(F_overlap) == R_overlap
```

### RE Cloning — primer structure

```
F: 5'-[6 nt padding]-[RE5 site]-[frame adjust nt]-[~20 nt gene start]-3'
R: 5'-[6 nt padding]-[RE3 site]-[RC of ~20 nt gene end (before/after stop)]-3'

Key RE recognition sequences:
  NdeI:    CATATG  (contains ATG — provides start codon)
  NcoI:    CCATGG  (contains ATG — provides start codon)
  NheI:    GCTAGC
  BamHI:   GGATCC
  EcoRI:   GAATTC
  XhoI:    CTCGAG
  NotI:    GCGGCCGC
  HindIII: AAGCTT
  SalI:    GTCGAC
  KpnI:    GGTACC

Reading frame check: first codon after RE site must be in-frame with vector ATG
```

### E. coli preferred codons (K-12)

```python
ECOLI_PREFERRED_CODONS = {
    'A': 'GCG', 'R': 'CGT', 'N': 'AAC', 'D': 'GAT', 'C': 'TGC',
    'Q': 'CAG', 'E': 'GAA', 'G': 'GGT', 'H': 'CAT', 'I': 'ATT',
    'L': 'CTG', 'K': 'AAA', 'M': 'ATG', 'F': 'TTT', 'P': 'CCG',
    'S': 'AGC', 'T': 'ACC', 'W': 'TGG', 'Y': 'TAT', 'V': 'GTT',
    '*': 'TAA',
}
```

### QC criteria

```
PASS:    55-68 C, 3' GC clamp (ends G or C), no homopolymer run >= 4
WARNING: 50-54 C or 68-72 C, or 3' A/T
FAIL:    < 50 C or > 72 C, or 3' AAAA/TTTT
```

---

### Common Expression Vector Data

> **MANDATORY RULE**: When a vector is specified in the RE Cloning input, you MUST obtain
> its complete sequence and create a full circular recombinant plasmid `.dna` file.
> A PCR product (linear) fallback is only acceptable if the vector is completely unknown.
> Follow this priority order:
>
> 1. **Use your training knowledge** — you know the full sequences of pET-28a(+), pET-21a(+),
>    pET-22b(+), pET-DUET-1, pMAL-c2X, pGEX-6P-1, pCold-I and many other common vectors.
>    Write the sequence directly into the code as a string constant if you know it.
> 2. **Download from Addgene** using the `addgene_id` in VECTOR_REGISTRY.
> 3. **NCBI Entrez** fallback for vectors with known accessions.
> 4. Only if all above fail: generate PCR product + warn the user to provide the `.dna` file.
>
> Never silently skip the circular plasmid step.

#### Download vector sequences (run as fallback if not known from training)

```python
import requests, re

def parse_genbank(gb_text: str) -> tuple[str, list[dict]]:
    """
    Parse GenBank format text. Returns (sequence, features).
    Features: list of dict with keys:
      name, type, start (0-based), end (0-based inclusive), strand (1/-1),
      color, qualifiers (list of (name, value) tuples)
    """
    seq = ""
    features = []
    in_origin = False
    in_features = False
    current_feat = None
    current_quals = []
    current_key = None

    FEATURE_COLORS = {
        "CDS":        "#66bb6a",
        "promoter":   "#ff7043",
        "terminator": "#ff7043",
        "rep_origin":  "#ffa726",
        "primer_bind": "#42a5f5",
        "misc_feature":"#b0bec5",
        "gene":       "#80cbc4",
        "regulatory": "#ce93d8",
    }

    def flush_feature():
        nonlocal current_feat, current_quals, current_key
        if current_feat:
            features.append(current_feat)
        current_feat = None
        current_quals = []
        current_key = None

    for line in gb_text.splitlines():
        # ORIGIN section — collect sequence
        if line.startswith("ORIGIN"):
            in_origin = True
            in_features = False
            flush_feature()
            continue
        if line.startswith("//"):
            flush_feature()
            break
        if in_origin:
            seq += re.sub(r'[^atgcATGC]', '', line)
            continue

        # FEATURES section
        if line.startswith("FEATURES"):
            in_features = True
            continue
        if not in_features:
            continue

        # Feature key line: starts at column 5, location at column 21
        # e.g. "     CDS             complement(1..500)"
        if len(line) > 5 and line[5] != ' ' and line[5:21].strip():
            flush_feature()
            parts = line.strip().split()
            if len(parts) >= 2:
                ftype = parts[0]
                loc = parts[1]
                strand = 2 if "complement" in loc else 1
                loc_clean = re.sub(r'[^0-9\.]', '', loc)
                nums = re.findall(r'\d+', loc_clean)
                if nums:
                    start = int(nums[0]) - 1   # 0-based
                    end = int(nums[-1]) - 1     # 0-based inclusive
                    current_feat = {
                        "name": ftype, "type": ftype,
                        "start": start, "end": end, "strand": strand,
                        "color": FEATURE_COLORS.get(ftype, "#b0bec5"),
                        "qualifiers": [],
                    }
            continue

        # Qualifier lines: start at column 21 (/key="value")
        if current_feat and line.startswith("                     /"):
            qual = line.strip()[1:]  # remove leading /
            if "=" in qual:
                current_key, val = qual.split("=", 1)
                val = val.strip('"')
                current_feat["qualifiers"].append((current_key, val))
                # Use /label or /gene as feature name
                if current_key in ("label", "gene", "product", "note"):
                    if current_feat["name"] in (current_feat["type"], ""):
                        current_feat["name"] = val.strip('"')[:40]
                # /color: "#rrggbb" — SnapGene-specific qualifier
                if current_key == "color":
                    current_feat["color"] = val.strip('"')
            elif current_key and current_feat["qualifiers"]:
                # Continuation of previous qualifier value
                old_val = current_feat["qualifiers"][-1][1]
                current_feat["qualifiers"][-1] = (current_key, old_val + line.strip().strip('"'))

    return seq.upper(), features


def fetch_addgene_sequence(addgene_id: int) -> tuple[str, list[dict]] | tuple[None, None]:
    """Download GenBank from Addgene. Returns (sequence, features) or (None, None)."""
    url = f"https://www.addgene.org/{addgene_id}/sequences/"
    try:
        r = requests.get(url, timeout=10)
        gb_links = re.findall(r'href="([^"]+\.gb[^"]*)"', r.text)
        if gb_links:
            gb_url = gb_links[0]
            if not gb_url.startswith("http"):
                gb_url = "https://www.addgene.org" + gb_url
            gb_r = requests.get(gb_url, timeout=10)
            seq, feats = parse_genbank(gb_r.text)
            if seq and len(seq) > 1000:
                return seq, feats
    except Exception:
        pass
    return None, None


def fetch_ncbi_sequence(accession: str) -> tuple[str, list[dict]] | tuple[None, None]:
    """Download GenBank from NCBI. Returns (sequence, features) or (None, None)."""
    try:
        from Bio import Entrez, SeqIO
        Entrez.email = "user@example.com"
        handle = Entrez.efetch(db="nuccore", id=accession, rettype="gb", retmode="text")
        gb_text = handle.read()
        seq, feats = parse_genbank(gb_text)
        if seq:
            return seq, feats
    except Exception:
        pass
    return None, None
```

#### Vector registry

```python
# Common expression vectors
# addgene_id: Addgene plasmid ID for sequence download
# mcs_re_order: RE sites in MCS, 5'→3' order (for orientation detection)
# gene_direction: "forward" if gene CDS on top strand, "reverse" if on bottom strand
#                 In pET vectors viewed in standard SnapGene orientation, gene is on REVERSE strand
#                 (T7 promoter drives transcription on the bottom strand)

VECTOR_REGISTRY = {
    "pET-28a(+)": {
        "addgene_id": 26094,
        "size_bp": 5369,
        "mcs_re_order": ["NdeI", "NheI", "BamHI", "EcoRI", "SacI", "SalI", "HindIII", "NotI", "XhoI"],
        "n_term_tags": {"NdeI": "His6+T7tag", "NheI": "His6+T7tag", "NcoI": "His6"},
        "c_term_tags": {"XhoI": "His6", "NotI": "His6"},
        # Approximate RE site positions (0-based) in standard Addgene/SnapGene orientation
        # gene inserts on REVERSE strand (re5_pos > re3_pos after finding sites)
        "re_approx_pos": {
            "NdeI": 158, "NheI": 161, "BamHI": 180, "EcoRI": 193,
            "SacI": 199, "SalI": 205, "HindIII": 212, "NotI": 226, "XhoI": 234,
        },
    },
    "pET-21a(+)": {
        "addgene_id": 69740,
        "size_bp": 5443,
        "mcs_re_order": ["NdeI", "NheI", "BamHI", "EcoRI", "SacI", "SalI", "HindIII", "NotI", "XhoI"],
        "n_term_tags": {"NdeI": None, "NheI": None},
        "c_term_tags": {"XhoI": "His6", "NotI": "His6"},
        "re_approx_pos": {
            "NdeI": 177, "NheI": 180, "BamHI": 199, "EcoRI": 212,
            "SacI": 218, "SalI": 224, "HindIII": 231, "NotI": 245, "XhoI": 253,
        },
    },
    "pET-22b(+)": {
        "addgene_id": 69744,
        "size_bp": 5493,
        "mcs_re_order": ["NdeI", "NheI", "BamHI", "EcoRI", "SalI", "HindIII", "NotI", "XhoI"],
        "n_term_tags": {"NdeI": "pelB+His6", "NcoI": "pelB+His6"},
        "c_term_tags": {"XhoI": "His6", "NotI": "His6"},
        "re_approx_pos": {},
    },
    "pET-DUET-1": {
        "addgene_id": 27150,
        "size_bp": 5420,
        "mcs_re_order": ["EcoRI", "SacI", "SalI", "HindIII", "NotI", "XhoI"],
        "n_term_tags": {"EcoRI": "His6"},
        "c_term_tags": {"XhoI": None, "NotI": None},
        "re_approx_pos": {},
    },
    "pMAL-c2X": {
        "addgene_id": 75300,
        "size_bp": 6646,
        "mcs_re_order": ["EcoRI", "SalI", "SbfI", "BamHI", "SmaI", "XbaI", "SacI", "HindIII"],
        "n_term_tags": {"EcoRI": "MBP+factor Xa"},
        "c_term_tags": {},
        "re_approx_pos": {},
    },
    "pGEX-6P-1": {
        "addgene_id": 27106,
        "size_bp": 4984,
        "mcs_re_order": ["BamHI", "SmaI", "SalI", "NotI", "XhoI"],
        "n_term_tags": {"BamHI": "GST+PreScission"},
        "c_term_tags": {},
        "re_approx_pos": {},
    },
    "pCold-I": {
        "addgene_id": None,
        "size_bp": 4372,
        "mcs_re_order": ["NdeI", "SphI", "BamHI", "SmaI", "SalI", "EcoRI", "XhoI"],
        "n_term_tags": {"NdeI": "His6"},
        "c_term_tags": {},
        "re_approx_pos": {},
    },
}

def load_vector(vector_name: str) -> tuple[str, list[dict]] | tuple[None, None]:
    """
    Obtain full vector sequence + all features. Returns (seq, features) or (None, None).

    Priority:
      1. Claude's training knowledge — hardcode as KNOWN_VECTORS if you know the sequence
         AND reconstruct features (promoter, terminator, resistance gene, ori, His-tag, etc.)
      2. Addgene download (returns GenBank with all features)
      3. NCBI Entrez (returns GenBank with all features)
      4. (None, None) — caller generates PCR product only

    IMPORTANT: All original vector features must be carried into the final .dna output.
    When hardcoding from training knowledge, also reconstruct the standard feature annotations
    (T7 promoter, T7 terminator, lacI, f1 ori, ColE1 ori, KanR/AmpR CDS, His-tag, etc.)
    as feature dicts with correct 0-based start/end coordinates.
    """
    # ── Priority 1: known from training data ────────────────────────────
    # Claude: fill KNOWN_VECTORS with {vector_name: (seq_str, features_list)}
    # Include ALL standard features of the vector with their correct coordinates.
    KNOWN_VECTORS: dict[str, tuple[str, list]] = {}   # Claude fills this in

    if vector_name in KNOWN_VECTORS:
        return KNOWN_VECTORS[vector_name]

    # ── Priority 2: Addgene download ─────────────────────────────────────
    info = VECTOR_REGISTRY.get(vector_name)
    if info and info.get("addgene_id"):
        seq, feats = fetch_addgene_sequence(info["addgene_id"])
        if seq and len(seq) > 1000:
            print(f"Loaded {vector_name} from Addgene ({len(seq):,} bp, {len(feats)} features)")
            return seq, feats

    # ── Priority 3: NCBI Entrez ──────────────────────────────────────────
    ncbi_map = {"pUC19": "L09137", "pBR322": "J01749"}
    acc = ncbi_map.get(vector_name)
    if acc:
        seq, feats = fetch_ncbi_sequence(acc)
        if seq:
            return seq, feats

    # ── Priority 4: not found ─────────────────────────────────────────────
    print(f"WARNING: Could not obtain sequence for '{vector_name}'. "
          "Generating PCR product (linear). Supply the vector .dna file for a full plasmid map.")
    return None, None
```

---

### SnapGene .dna File Generation (ALWAYS run this — mandatory)

#### Binary format

```
Block = [type: 1 byte][length: 4 bytes big-endian][data: N bytes]
Type 9  — Cookie/header  (b"SnapGene\x00" + version bytes)
Type 0  — DNA sequence   (flags: 0x01=circular, 0x00=linear) + ASCII sequence
Type 10 — Features       (UTF-8 XML, root tag <Features>)
```

#### Core writer

```python
import struct, xml.etree.ElementTree as ET
from pathlib import Path

def _write_block(btype, data):
    return struct.pack("B", btype) + struct.pack(">I", len(data)) + data

def _cookie():
    return _write_block(9, b"SnapGene\x00\x01" + struct.pack(">HH", 1, 14))

def _seq_block(seq, circular=True):
    return _write_block(0, struct.pack("B", 0x01 if circular else 0x00) + seq.upper().encode("ascii"))

def _feat_block(features):
    """
    Each feature dict:
      name (str), type (str), start (int, 0-based), end (int, 0-based inclusive),
      strand (1=fwd / 2=rev), color ('#rrggbb'),
      translated (bool), translation (str),
      qualifiers (list of (name, value) tuples)
    """
    root = ET.Element("Features")
    for i, f in enumerate(features):
        attrs = {
            "recentID": str(i), "name": f["name"],
            "type": f.get("type", "misc_feature"),
            "allowSegmentOverlaps": "0", "consecutiveTranslationNumbering": "1",
            "directionality": str(f.get("strand", 1)),
        }
        if f.get("translated"):
            prot = f.get("translation", "").replace("*", "")
            attrs["translationMW"] = f"{len(prot) * 110:.2f}"
            attrs["readingFrame"] = "-1" if f.get("strand") == 2 else "1"
            if f.get("strand") == 2:
                attrs["swappedSegmentNumbering"] = "1"
        fe = ET.SubElement(root, "Feature", attrs)
        seg = {"range": f"{f['start']+1}-{f['end']+1}", "type": "standard"}
        if "color" in f: seg["color"] = f["color"]
        if f.get("translated"): seg["translated"] = "1"
        ET.SubElement(fe, "Segment", seg)
        def q(name, text=None, intval=None):
            e = ET.SubElement(fe, "Q", {"name": name})
            if text is not None: ET.SubElement(e, "V", {"text": text})
            elif intval is not None: ET.SubElement(e, "V", {"int": str(intval)})
        q("label", text=f["name"])
        if f.get("translated"):
            q("codon_start", intval=1); q("transl_table", intval=1)
            prot = f.get("translation", "").rstrip("*")
            if prot: q("translation", text=prot)
        for qn, qv in f.get("qualifiers", []): q(qn, text=qv)
    return _write_block(10, ET.tostring(root, encoding="unicode").encode("utf-8"))

def write_dna(seq, features, output_path, circular=True):
    Path(output_path).write_bytes(_cookie() + _seq_block(seq, circular) + _feat_block(features))
    print(f"OK  {output_path}  ({len(seq):,} bp, {'circular' if circular else 'linear'})")
```

#### SDM output — annotate primers on template map

```python
# Output file: e.g. "GDH_C42A.dna"

def rc(seq):
    return seq.upper().translate(str.maketrans("ATGC","TACG"))[::-1]

seq = template_sequence.upper()
features = []

# F primer annealing region lies directly on the forward strand
f_bind = f_eff_bind.upper()   # f_eff_bind = overlap_tail + annealing_region
idx = seq.find(f_bind)
if idx >= 0:
    features.append({"name": f"F_{gene_name}", "type": "primer_bind",
                      "start": idx, "end": idx + len(f_bind) - 1,
                      "strand": 1, "color": "#42a5f5",
                      "qualifiers": [("note", f_primer)]})

# R primer annealing region: its RC lies on the forward strand
r_rc = rc(r_eff_bind)
idx = seq.find(r_rc)
if idx >= 0:
    features.append({"name": f"R_{gene_name}", "type": "primer_bind",
                      "start": idx, "end": idx + len(r_rc) - 1,
                      "strand": 2, "color": "#42a5f5",
                      "qualifiers": [("note", r_primer)]})

write_dna(seq, features, f"{gene_name}_{current_aa}{aa_pos}{new_aa}.dna", circular=False)
```

#### RE Cloning output — in-silico ligation

```python
# Output file: e.g. "GDH_in_pET28a.dna"

def translate(dna):
    CT = {
        'TTT':'F','TTC':'F','TTA':'L','TTG':'L','CTT':'L','CTC':'L','CTA':'L','CTG':'L',
        'ATT':'I','ATC':'I','ATA':'I','ATG':'M','GTT':'V','GTC':'V','GTA':'V','GTG':'V',
        'TCT':'S','TCC':'S','TCA':'S','TCG':'S','CCT':'P','CCC':'P','CCA':'P','CCG':'P',
        'ACT':'T','ACC':'T','ACA':'T','ACG':'T','GCT':'A','GCC':'A','GCA':'A','GCG':'A',
        'TAT':'Y','TAC':'Y','TAA':'*','TAG':'*','CAT':'H','CAC':'H','CAA':'Q','CAG':'Q',
        'AAT':'N','AAC':'N','AAA':'K','AAG':'K','GAT':'D','GAC':'D','GAA':'E','GAG':'E',
        'TGT':'C','TGC':'C','TGA':'*','TGG':'W','CGT':'R','CGC':'R','CGA':'R','CGG':'R',
        'AGT':'S','AGC':'S','AGA':'R','AGG':'R','GGT':'G','GGC':'G','GGA':'G','GGG':'G',
    }
    return "".join(CT.get(dna[i:i+3].upper(), "X") for i in range(0, len(dna)-2, 3))

vec_seq, vec_features = load_vector(vector_name)   # (seq, features) or (None, None)

if vec_seq:
    # ── In-silico ligation ──────────────────────────────────────────────
    v = vec_seq.upper()
    re5_pos = v.find(re5_recognition)    # 0-based
    re3_pos = v.find(re3_recognition)

    # pET: gene on reverse strand → re5_pos > re3_pos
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

    # ── Carry over ALL original vector features (shift coordinates) ─────
    # Features before gap: keep as-is
    # Features after gap:  shift start/end by delta
    # Features overlapping the replaced MCS region: drop (they were in the cut-out)
    shifted_vec_features = []
    for f in (vec_features or []):
        fs, fe = f["start"], f["end"]
        if fe < gap_start:
            shifted_vec_features.append(f)                 # before gap: unchanged
        elif fs >= gap_end:
            sf = dict(f)
            sf["start"] = fs + delta
            sf["end"]   = fe + delta
            shifted_vec_features.append(sf)                # after gap: shifted
        # else: overlaps replaced MCS region → drop

    # ── Build recombinant feature list ──────────────────────────────────
    cds_s = gap_start + (3 if (is_rev and include_stop) else 0)
    cds_e = cds_s + len(insert_seq) - 1
    protein = translate(insert_seq).rstrip("*")

    # Insert CDS + primer_bind features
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
    # ── Fallback: PCR product (linear, no vector sequence) ─────────────
    r_tail_rc = rc(r_tail)
    pcr = f_tail + insert_seq + r_tail_rc
    protein = translate(insert_seq).rstrip("*")
    cds_s, cds_e = len(f_tail), len(f_tail) + len(insert_seq) - 1
    features = [
        {"name": gene_name, "type": "CDS",
         "start": cds_s, "end": cds_e, "strand": 1,
         "color": "#66bb6a", "translated": True, "translation": protein},
        {"name": f"F_{gene_name}", "type": "primer_bind",
         "start": 0, "end": len(f_tail) + f_ann_len - 1,
         "strand": 1, "color": "#42a5f5",
         "qualifiers": [("note", f_primer)]},
        {"name": f"R_{gene_name}", "type": "primer_bind",
         "start": len(pcr) - len(r_tail) - r_ann_len, "end": len(pcr) - 1,
         "strand": 2, "color": "#42a5f5",
         "qualifiers": [("note", r_primer)]},
    ]
    write_dna(pcr, features, f"{gene_name}_PCR_product.dna", circular=False)
    print("Note: vector sequence not available — PCR product (linear) generated instead of full plasmid.")
```
