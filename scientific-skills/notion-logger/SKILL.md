---
name: notion-logger
description: |
  Notion 작업 로깅 + Telegram 알림 자동화.
  Team Lead/Logger 에이전트에서 사용.
  한 번 호출하면 elapsed 자동계산, 진행상황, 완료/실패 상태 모두 기록.
license: Proprietary
---

# Notion Logger Skill

## 언제 사용하나?

- 팀 작업을 Notion에 기록해야 할 때 (TEAM_LEAD_TASKS_DB, WORK_LOGS_DB)
- 작업 시간(elapsed), 파일 경로, 결과를 자동으로 추적하고 싶을 때
- Telegram 알림을 자동으로 보내고 싶을 때

## 임포트

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "claude-scientific-skills/scientific-skills/notion-logger"))
from notion_logger import NotionLogger
```

## 최소 예시 (3줄)

```python
nl = NotionLogger()
lead_page_id = nl.start("데이터 분석", "repo-name", "session-id-123", "sonnet-4-6")
nl.done(lead_page_id, "분석 완료: 이상치 발견", "results.py; chart.png")
```

## 전체 예시 (with progress)

```python
nl = NotionLogger()
lead_page_id = nl.start(
    "모델 재학습",
    repo="Kinetic-modeling",
    session_id="abc-def-123",
    model="sonnet-4-6",
    objective="배치별 eta 피팅 자동화"
)

# 중간 진행 상황 (선택사항)
nl.progress(lead_page_id, "배치 1/5 완료")
nl.progress(lead_page_id, "배치 3/5 완료")

# 작업 완료
nl.done(
    lead_page_id,
    "5개 배치 피팅 완료 (R² > 0.95)",
    "models/eta_fitted.pkl; analyses/fit_report.png"
)
```

## 실패 처리

```python
try:
    # ... 작업 ...
    nl.done(lead_page_id, "결과", "file.py")
except Exception as e:
    nl.failed(lead_page_id, f"API 오류: {str(e)}")
```

## DB 필드 레퍼런스

### TEAM_LEAD_TASKS_DB (`31cf91ac-a96f-819e-813d-e1f3dce80bf7`)

| 필드 | 타입 | 자동 채우기? |
|------|------|-------------|
| Name | title | start() ← `{task_name} [YYMMDD-HHMM]` |
| Repo | multi_select | start() |
| Model | select | start() |
| Session ID | rich_text | start() |
| Started | date | start() |
| Elapsed (s) | number | done() / failed() |
| File Paths | rich_text | done() / failed() |

### WORK_LOGS_DB (`31cf91ac-a96f-81ae-bc8e-fa6bac46b3b7`)

| 이벤트 | 생성 시점 |
|--------|----------|
| agent_start | start() |
| progress | progress() |
| agent_done | done() |
| agent_failed | failed() |

> **주의:** WORK_LOGS_DB에는 Elapsed 필드 없음 → Result 텍스트에 `Elapsed: {n}s` 포함.

## Telegram 알림 형식

완료:
```
[OK] 모델 재학습
Elapsed: 156s
Files: models/eta_fitted.pkl; analyses/fit_report.png
5개 배치 피팅 완료 (R² > 0.95)
```

실패:
```
[FAILED] 데이터 분석
Elapsed: 45s
Error: Database connection timeout
```

## session_id는 어디서 가져오나?

에이전트 프롬프트에 이미 포함됨 (CEO/TeamCreate에서 주입):
```python
session_id = "{session_id}"  # 프롬프트 변수
```

받지 못한 경우 UUID 자동 생성:
```python
from uuid import uuid4
session_id = str(uuid4())[:8]
```
