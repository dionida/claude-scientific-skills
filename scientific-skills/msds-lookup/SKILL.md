# MSDS Lookup Skill

## Overview

PubChem REST API를 활용하여 화학물질의 MSDS(Material Safety Data Sheet) 정보를 조회하고,
GHS(Globally Harmonized System) 분류 기반으로 위험도를 자동 평가하는 스킬입니다.

## Features

### 1. Chemical Search
- **이름 검색**: 화학물질 일반명/IUPAC명으로 검색
- **CAS 번호 검색**: CAS Registry Number로 검색
- **배치 검색**: 여러 화학물질을 한 번에 조회

### 2. Information Retrieved
- IUPAC 이름
- 분자식 (Molecular Formula)
- 분자량 (Molecular Weight)
- PubChem CID
- GHS 분류 정보 (위험 문구, 픽토그램, 신호어)

### 3. Hazard Classification
자동 위험도 3단계 분류:

| Level | Criteria | Action |
|-------|----------|--------|
| **HIGH** | Signal word "Danger", acute toxicity, carcinogen, explosive, pyrophoric | 별도 안전 섹션, 후드 사용 필수 |
| **MEDIUM** | Signal word "Warning", irritant, flammable, corrosive | 표준 취급 지침 준수 |
| **LOW** | No significant hazard keywords, GRAS | 일반 취급 가능 |

### 4. Caching
- 경로: `~/.claude/msds_cache/`
- 형식: JSON (MD5 hash 파일명)
- 만료: 30일
- 자동 관리: 만료 캐시 자동 삭제

## Installation

추가 패키지 설치 불필요. Python 3.8+ 표준 라이브러리만 사용.

## Usage

### CLI

```bash
# 기본 데모 (ethanol, acetonitrile, sodium hydroxide)
python msds_lookup.py

# 이름으로 검색
python msds_lookup.py --name "acetonitrile"

# CAS 번호로 검색
python msds_lookup.py --cas "75-05-8"

# 배치 검색
python msds_lookup.py --batch "ethanol,acetonitrile,sodium hydroxide"

# 캐시 무시
python msds_lookup.py --name "ethanol" --no-cache

# 캐시 전체 삭제
python msds_lookup.py --clear-cache

# 상세 로그
python msds_lookup.py --name "ethanol" --verbose
```

### Python API

```python
from msds_lookup import lookup_chemical, lookup_batch, classify_hazard

# 단일 조회
result = lookup_chemical(name="acetonitrile")
print(result["hazard"]["level"])  # "HIGH"
print(result["molecular_formula"])  # "C2H3N"

# CAS 번호로 조회
result = lookup_chemical(cas="75-05-8")

# 배치 조회
results = lookup_batch(["ethanol", "acetonitrile", "sodium hydroxide"])
for r in results:
    print(f"{r['query']}: {r['hazard']['level']}")

# 캐시 없이 조회
result = lookup_chemical(name="ethanol", use_cache=False)
```

### hypothesis-generation 스킬과 통합

hypothesis-generation 스킬의 단계 6 (실험 설계) 이후 자동으로 호출됩니다:

```python
from msds_lookup import lookup_chemical

# 실험에서 사용할 화학물질 목록 추출
chemicals = ["formate", "galactose", "acetonitrile"]

# 각 물질 조회 및 위험도 분류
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

- PubChem 데이터에 의존: 모든 화학물질을 찾을 수 없을 수 있음
- GHS 분류는 키워드 기반: 실제 SOP/안전작업서와 차이가 있을 수 있음
- 참고용 자료: 공식 MSDS 문서를 반드시 확인해야 함
- 네트워크 필요: 오프라인에서는 캐시된 데이터만 사용 가능

## Related Skills

- **hypothesis-generation**: 실험 설계 시 자동 안전정보 통합
- **md-task-builder**: 실험 프로토콜에 안전정보 섹션 자동 추가

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-03-13 | Initial release: PubChem API, GHS classification, caching |
