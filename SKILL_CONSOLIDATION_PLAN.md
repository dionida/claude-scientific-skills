# 스킬 통합 및 재구성 계획

## 📋 개요
현재 분산된 51개 스킬을 9개의 통합 카테고리로 재조직하여 워크플로우 최적화 및 중복 제거

---

## 1️⃣ 코드 품질 & 아키텍처 (Code Quality & Architecture)

### 통합 스킬
- `code-excellence` → SOLID 원칙 적용
- `solid-principles` → SOLID 자동 적용
- `simplify` → 코드 품질/효율성 검토

### 통합 전략
**단일 메타-스킬 생성: `code-quality`**
- 입력: 코드 리뷰 요청
- 출력: SOLID 원칙 기반 구조 분석 + 개선안 + 효율성 최적화
- 적용 시점: 새 코드 작성 시 또는 리팩토링 전
- 비용 절감: Haiku 워커 사용 (구조 분석)

### 예상 토큰 소비
- 소규모 파일 (< 500줄): ~2-3K 토큰
- 중규모 파일 (500-2000줄): ~5-8K 토큰

---

## 2️⃣ Git 워크플로우 (Git Workflow Manager)

### 규칙 정의
- **커밋**: 자주 (기능 단위, 논리적 변경 단위)
- **머지**: 기능 묶음 단위로 정리 후 PR 생성
- **브랜치**: 사용자 요청 시에만 생성
  - `feature/*` - 새 기능
  - `fix/*` - 버그 픽스
  - `docs/*` - 문서
  - `refactor/*` - 리팩토링

### 자동화
```bash
# 커밋 후 자동 검사
- 커밋 메시지 형식 검증
- 테스트 실행
- Lint 체크
```

### 예상 토큰 소비
- 커밋당: ~200-500 토큰
- PR 분류/병합 준비: ~2-3K 토큰

---

## 3️⃣ 과학 연구 & 가설 생성 (Research Ideation & Validation)

### 통합 스킬
- `scientific-brainstorming` → 아이디어 발상
- `scientific-critical-thinking` → 증거 평가
- `hypothesis-generation` → 가설 & 메커니즘
- `research-discussion` → 결과 분석/토론
- `research-commons` → 공통 규칙

### 통합 전략
**메타-스킬 생성: `research-ideation`**
- Phase 1: 아이디어 브레인스토밍 (interdisciplinary 연결)
- Phase 2: 비판적 검토 (bias, confound, design flaw 식별)
- Phase 3: 가설 수립 (testable predictions + 메커니즘)
- Phase 4: 토론 & 해석 (literature와의 비교)

### 실행 흐름
```
아이디어 → 비판적 검토 → 가설 수립 → 문헌 비교 → 실험 설계
```

### 예상 토큰 소비
- 간단한 아이디어: ~4-6K 토큰
- 복잡한 프로젝트: ~12-15K 토큰

---

## 4️⃣ 화학물질 & 데이터 분석 (Chemical & Data Analysis)

### 통합 스킬
- `msds-lookup` → MSDS 조회
- `exploratory-data-analysis` → 과학 데이터 EDA
- `lab-eda` → 실험실 특화 EDA (kinetic, HPLC, protein)

### 통합 전략
**메타-스킬 생성: `lab-data-analysis`**
- 선행 단계: `msds-lookup` 으로 화학물질 안전 확인
- Phase 1: 데이터 구조 & 품질 진단
  - 일반 데이터: `exploratory-data-analysis` (200+ 형식)
  - 실험실 특화 (kinetic, HPLC): `lab-eda`
- Phase 2: 정규성, 이상치, 분포 분석
- Phase 3: 가시화 준비 (다음 단계로 연결)

### 예상 토큰 소비
- 소규모 EDA: ~3-5K 토큰
- 중규모 EDA: ~8-12K 토큰
- MSDS 조회: ~500-800 토큰/물질

---

## 5️⃣ 과학 시각화 & 다이어그램 (Scientific Visualization)

### 통합 스킬
- `scientific-schematics` → 과학 다이어그램 (AI 생성)
- `scientific-visualization` → 논문급 멀티패널 시각화
- `matplotlib` → 세밀한 커스터마이징
- `lab-viz` → 실험실 데이터 시각화 (HPLC, kinetic, progress curves)

### 통합 전략
**메타-스킬 생성: `publication-figures`**
- 입력: 데이터 + 저널 요구사항 + 그림 설명
- Phase 1: 그림 타입 선택
  - 실험 schematic → `scientific-schematics` (AI, 반복 개선)
  - 데이터 시각화 → `lab-viz` (kinetic, HPLC, timecourse)
  - 일반 통계 시각화 → `scientific-visualization`
- Phase 2: 세부 커스터마이징 → `matplotlib` 세밀 조정
- Phase 3: 색상, 폰트, 레이아웃 최종 검증

### 예상 토큰 소비
- 단일 패널: ~2-3K 토큰
- 멀티패널 (4패널): ~6-10K 토큰
- Schematic 재생성: ~1-2K 토큰/반복

---

## 6️⃣ 통계 분석 (Statistical Analysis)

### 통합 스킬
- `seaborn` → 통계 시각화 (빠른 탐색)
- `statistical-analysis` → 검정 선택 & APA 리포팅

### 통합 전략
**메타-스킬 생성: `stats-workflow`**
- Phase 1: 데이터 특성 파악 → `seaborn` (분포, 관계 시각화)
- Phase 2: 적절한 검정 선택 → `statistical-analysis`
  - 가정 검사 (정규성, 등분산)
  - 검정 실행 (t-test, ANOVA, regression 등)
  - 사후 검정 (post-hoc)
- Phase 3: APA 형식 리포팅

### 예상 토큰 소비
- 간단한 분석 (t-test): ~2-3K 토큰
- 복잡한 분석 (mixed model, multiple comparison): ~5-8K 토큰

---

## 7️⃣ 논문 작성 & 검토 (Manuscript & Peer Review)

### 통합 스킬
- `manuscript-writer` → 논문 작성 (deep research 포함)
- `scientific-writing` → 과학 논문 문체
- `peer-review` → 구조화된 리뷰 (checklist)

### 통합 전략
**메타-스킬 생성: `manuscript-pipeline`**
- Phase 1: 섹션 아웃라인 작성 → `manuscript-writer` (research-lookup 통합)
- Phase 2: 본문 작성 → `scientific-writing` (문단, 논리 흐름)
- Phase 3: 자가 검토 → `peer-review` (방법론, 통계, 보고 표준 검증)
- Phase 4: 최종 검수 (CONSO 규격, ethics 준수 확인)

### 예상 토큰 소비
- 아웃라인 + Introduction: ~8-12K 토큰
- Methods/Results 섹션: ~10-15K 토큰
- Discussion 작성: ~12-18K 토큰
- 자가 피어리뷰: ~3-5K 토큰

---

## 8️⃣ 비활성화: pyopenms

### 이유
- 전문성: 고급 질량분석 파이프라인 (단백질 정량화)
- 빈도: 현재 프로젝트에서 사용 빈도 낮음
- 복잡도: 별도 설치 & 라이선스 필요

### 활성화 조건
프로젝트에서 LC-MS/MS 단백질 정량화 작업 시작 시 재활성화

---

## 9️⃣ 기타 유지 스킬

### 문서 & 파일 관리 (유지)
- pdf, pptx, docx, xlsx, markitdown
- markdown-mermaid-writing, md-task-builder

### 검색 & 외부 서비스 (유지)
- literature-review, research-lookup, research-assistant
- gdrive, onedrive, parallel-web, perplexity-search
- pubmed-database, openalex-database

### 팀 & 운영 (유지)
- asana-extended-api, asana-manager, team-dashboard, weekly-briefing
- git-workflow-manager, agent-guardian

### 분석 & 최적화 (유지)
- biopython, bioservices
- pymc, pymoo, sympy, statsmodels, scikit-learn
- kinetic-bo-pipeline, primer-design, experiment-hub
- conda-env-manager, get-available-resources
- keybindings-help, loop, claude-api
- journal-presentation-maker, reference-surveyor, scholar-evaluation
- improvement-analyzer, offer-k-dense-web

---

## 📊 통합 후 스킬 맵 (11개 활성 메타-스킬)

```
1. code-quality           (SOLID + 품질검토)
2. git-workflow           (커밋자주, 머지묶음, 브랜치요청)
3. research-ideation      (아이디어→가설→토론)
4. lab-data-analysis      (MSDS + EDA)
5. publication-figures    (schematic + 데이터시각화 + 커스터마이징)
6. stats-workflow         (seaborn + 검정 + 리포팅)
7. manuscript-pipeline    (아웃라인→본문→피어리뷰)
8. [유지] 검색/문헌
9. [유지] 팀관리/Git
10. [유지] 고급분석 (PyMC, Pymoo, 등)
11. [유지] 도메인특화 (biopython, primer-design, kinetic)
```

---

## ⏱️ 구현 일정

| Phase | 작업 | 예상 토큰 |
|-------|------|---------|
| 1 | code-quality 메타-스킬 생성 | 3-4K |
| 2 | research-ideation 메타-스킬 생성 | 5-6K |
| 3 | lab-data-analysis 메타-스킬 생성 | 4-5K |
| 4 | publication-figures 메타-스킬 생성 | 6-8K |
| 5 | stats-workflow 메타-스킬 생성 | 3-4K |
| 6 | manuscript-pipeline 메타-스킬 생성 | 5-6K |
| 7 | 문서화 & 테스트 | 3-4K |
| **총합** | | **29-37K 토큰** |

---

## 🎯 기대 효과

1. **인지 부하 감소**: 51개 → 11개 메타-스킬 (78% 단순화)
2. **워크플로우 명확화**: 아이디어 → 가설 → 실험 → 분석 → 논문의 선형 파이프라인
3. **비용 절감**: 통합으로 중복 검사 제거 (예상 10-15% 토큰 절감)
4. **일관성**: 공통 규칙 & 출력 형식 통일

---

## ✅ 다음 단계

1. ~~계획 작성~~ ✓
2. Phase 1: code-quality 메타-스킬 구현
3. Phase 2-6: 각 메타-스킬 순차 구현
4. 통합 문서화 및 사용 가이드 작성
