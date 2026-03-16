"""
NotionLogger — Notion 작업 로깅 + Telegram 알림 자동화

사용법:
    nl = NotionLogger()
    lead_page_id = nl.start("작업명", "repo", "session-id", "sonnet-4-6")
    nl.progress(lead_page_id, "중간 진행 메시지")
    nl.done(lead_page_id, "결과 요약", "file1.py; file2.png")
    # 또는
    nl.failed(lead_page_id, "에러 메시지")
"""

import sys
import io
import time
import json
import requests
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TEAM_LEAD_TASKS_DB = "31cf91ac-a96f-819e-813d-e1f3dce80bf7"
WORK_LOGS_DB       = "31cf91ac-a96f-81ae-bc8e-fa6bac46b3b7"
NOTION_API_BASE    = "https://api.notion.com/v1"
NOTION_VERSION     = "2022-06-28"
REQUEST_TIMEOUT    = 15


class NotionLogger:
    """
    Notion 작업 로깅 + Telegram 알림 클래스.

    flwo:
        1. nl = NotionLogger()
        2. lead_page_id = nl.start("작업명", "repo", "session_id", "sonnet-4-6")
        3. nl.progress(lead_page_id, "진행 메시지")  # 선택
        4. nl.done(lead_page_id, "결과 요약", "파일.py")
           또는 nl.failed(lead_page_id, "에러 메시지")
    """

    def __init__(self) -> None:
        secrets_path = Path.home() / ".claude" / "secrets.json"
        self._secrets = json.loads(secrets_path.read_text(encoding="utf-8"))
        self._headers = {
            "Authorization": f"Bearer {self._secrets['NOTION_TOKEN']}",
            "Notion-Version": NOTION_VERSION,
            "Content-Type": "application/json",
        }
        self._task_start = time.time()
        self._task_name: str = ""
        self._model: str = ""

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(
        self,
        task_name: str,
        repo: str,
        session_id: str,
        model: str,
        objective: str = "",
    ) -> str:
        """
        작업 시작 — TEAM_LEAD_TASKS_DB 페이지 생성 + agent_start 로그 기록.

        Returns:
            lead_page_id (str): 이후 progress/done/failed 호출에 필요한 Notion 페이지 ID
        """
        self._task_start = time.time()
        self._task_name  = task_name
        self._model      = model
        self._objective  = objective

        now_iso   = datetime.now(timezone.utc).isoformat()
        name_tag  = f"{task_name} [{datetime.now().strftime('%y%m%d-%H%M')}]"

        # TEAM_LEAD_TASKS_DB 페이지 생성
        resp = requests.post(
            f"{NOTION_API_BASE}/pages",
            headers=self._headers,
            json={
                "parent": {"database_id": TEAM_LEAD_TASKS_DB},
                "properties": {
                    "Name":       {"title":       [{"text": {"content": name_tag}}]},
                    "Model":      {"select":      {"name": model}},
                    "Started":    {"date":        {"start": now_iso}},
                    "Session ID": {"rich_text":   [{"text": {"content": session_id}}]},
                    "Repo":       {"multi_select": [{"name": repo}]},
                    "Elapsed (s)":{"number":      0},
                    "File Paths": {"rich_text":   [{"text": {"content": ""}}]},
                },
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        lead_page_id: str = resp.json()["id"]

        # WORK_LOGS_DB — agent_start
        self._log_event(
            lead_page_id=lead_page_id,
            event="agent_start",
            status="running",
            result=f"작업 시작: {task_name}",
            file_paths="",
            session_id=session_id,
        )

        return lead_page_id

    def progress(self, lead_page_id: str, message: str) -> None:
        """중간 진행 상황을 WORK_LOGS_DB에 기록 (선택사항)."""
        self._log_event(
            lead_page_id=lead_page_id,
            event="progress",
            status="running",
            result=message,
            file_paths="",
        )

    def done(
        self,
        lead_page_id: str,
        result_summary: str,
        file_paths: str,
        additional_info: Optional[dict] = None,
    ) -> None:
        """
        작업 완료 — elapsed 자동계산, Notion 업데이트, Telegram 알림.

        Args:
            lead_page_id:   start() 반환값
            result_summary: "분석 완료: 이상치 3개" 등
            file_paths:     "file1.py; file2.png" (세미콜론 구분)
            additional_info: {"github_url": "...", "asana_gid": "..."} (선택)
        """
        elapsed = int(time.time() - self._task_start)

        # WORK_LOGS_DB — agent_done
        result_text = f"Elapsed: {elapsed}s | {result_summary}"
        if additional_info:
            extras = " | ".join(f"{k}: {v}" for k, v in additional_info.items())
            result_text += f" | {extras}"

        self._log_event(
            lead_page_id=lead_page_id,
            event="agent_done",
            status="done",
            result=result_text,
            file_paths=file_paths,
        )

        # TEAM_LEAD_TASKS_DB 업데이트
        self._update_lead_page(lead_page_id, elapsed, file_paths)

        # Notion 페이지 본문
        self._write_page_body(lead_page_id, result_summary, elapsed)

        # Telegram 알림
        msg = (
            f"[OK] {self._task_name}\n"
            f"Elapsed: {elapsed}s\n"
            f"Files: {file_paths or '(없음)'}\n"
            f"{result_summary}"
        )
        self._send_telegram(msg)

    def failed(self, lead_page_id: str, error_message: str) -> None:
        """
        작업 실패 — elapsed 자동계산, Notion 업데이트, Telegram 알림.

        Args:
            lead_page_id:  start() 반환값
            error_message: 에러 내용
        """
        elapsed = int(time.time() - self._task_start)

        # WORK_LOGS_DB — agent_failed
        self._log_event(
            lead_page_id=lead_page_id,
            event="agent_failed",
            status="failed",
            result=f"Elapsed: {elapsed}s | {error_message}",
            file_paths="",
        )

        # TEAM_LEAD_TASKS_DB 업데이트
        self._update_lead_page(lead_page_id, elapsed, "")

        # Notion 페이지 본문 (실패)
        self._write_page_body(lead_page_id, f"FAILED: {error_message}", elapsed)

        # Telegram 알림
        msg = (
            f"[FAILED] {self._task_name}\n"
            f"Elapsed: {elapsed}s\n"
            f"Error: {error_message}"
        )
        self._send_telegram(msg)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _log_event(
        self,
        lead_page_id: str,
        event: str,
        status: str,
        result: str,
        file_paths: str,
        session_id: str = "",
    ) -> None:
        label_map = {
            "agent_start": "start",
            "progress":    "progress",
            "agent_done":  "done",
            "agent_failed":"failed",
        }
        label = label_map.get(event, event)
        name  = f"[{label}] {self._task_name}"

        props: dict = {
            "Name":   {"title":    [{"text": {"content": name}}]},
            "Event":  {"select":   {"name": event}},
            "Role":   {"select":   {"name": "logger"}},
            "Model":  {"select":   {"name": self._model or "sonnet-4-6"}},
            "Status": {"select":   {"name": status}},
            "Task":   {"rich_text":[{"text": {"content": self._task_name}}]},
            "Result": {"rich_text":[{"text": {"content": result[:2000]}}]},
            "Project":{"relation": [{"id": lead_page_id}]},
        }
        if session_id:
            props["Session ID"] = {"rich_text": [{"text": {"content": session_id}}]}
        if file_paths:
            props["File Paths"] = {"rich_text": [{"text": {"content": file_paths}}]}

        try:
            r = requests.post(
                f"{NOTION_API_BASE}/pages",
                headers=self._headers,
                json={"parent": {"database_id": WORK_LOGS_DB}, "properties": props},
                timeout=REQUEST_TIMEOUT,
            )
            r.raise_for_status()
        except Exception as exc:
            print(f"[NotionLogger] WORK_LOGS 기록 실패: {exc}", file=sys.stderr)

    def _update_lead_page(
        self, lead_page_id: str, elapsed: int, file_paths: str
    ) -> None:
        try:
            r = requests.patch(
                f"{NOTION_API_BASE}/pages/{lead_page_id}",
                headers=self._headers,
                json={
                    "properties": {
                        "Elapsed (s)": {"number":    elapsed},
                        "File Paths":  {"rich_text": [{"text": {"content": file_paths}}]},
                    }
                },
                timeout=REQUEST_TIMEOUT,
            )
            r.raise_for_status()
        except Exception as exc:
            print(f"[NotionLogger] lead 페이지 업데이트 실패: {exc}", file=sys.stderr)

    def _write_page_body(
        self, lead_page_id: str, result_summary: str, elapsed: int
    ) -> None:
        objective_text = getattr(self, "_objective", "") or "(없음)"
        children = [
            {"object": "block", "type": "heading_2",
             "heading_2": {"rich_text": [{"text": {"content": "Objective"}}]}},
            {"object": "block", "type": "paragraph",
             "paragraph": {"rich_text": [{"text": {"content": objective_text}}]}},
            {"object": "block", "type": "heading_2",
             "heading_2": {"rich_text": [{"text": {"content": "Result"}}]}},
            {"object": "block", "type": "paragraph",
             "paragraph": {"rich_text": [{"text": {"content": f"Elapsed: {elapsed}s | {result_summary}"}}]}},
        ]
        try:
            r = requests.patch(
                f"{NOTION_API_BASE}/blocks/{lead_page_id}/children",
                headers=self._headers,
                json={"children": children},
                timeout=REQUEST_TIMEOUT,
            )
            r.raise_for_status()
        except Exception as exc:
            print(f"[NotionLogger] 페이지 본문 작성 실패: {exc}", file=sys.stderr)

    def _send_telegram(self, text: str) -> None:
        bot_token = self._secrets.get("TELEGRAM_BOT_TOKEN", "")
        chat_id   = self._secrets.get("TELEGRAM_ALLOWED_USER_IDS", [""])[0]
        if not bot_token or not chat_id:
            print("[NotionLogger] Telegram 토큰/chat_id 없음 — 알림 건너뜀", file=sys.stderr)
            return
        try:
            r = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": chat_id, "text": text},
                timeout=REQUEST_TIMEOUT,
            )
            r.raise_for_status()
        except Exception as exc:
            print(f"[NotionLogger] Telegram 알림 실패: {exc}", file=sys.stderr)
