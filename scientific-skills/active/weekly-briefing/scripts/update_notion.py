"""Weekly Briefing 결과를 Notion 페이지에 업로드"""
import json
import sys
import io
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TEMP_DIR = Path(r"C:\Users\Jahyun\.claude\briefing_temp")
PARENT_PAGE_ID = "4a21305c4f524bba92caeb7dcb6a7be0"  # 실험계획 점검 in Asana — 합본
NOTION_API = "https://api.notion.com/v1"

secrets = json.loads(Path("~/.claude/secrets.json").expanduser().read_text(encoding="utf-8"))
NOTION_TOKEN = secrets["NOTION_TOKEN"]


def _notion_request(method, path, data=None):
    url = f"{NOTION_API}{path}"
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data else None
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {NOTION_TOKEN}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        },
        method=method,
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _load_json(filename):
    f = TEMP_DIR / filename
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding="utf-8"))


def _text(content, url=None):
    t = {"type": "text", "text": {"content": str(content)}}
    if url:
        t["text"]["link"] = {"url": url}
    return t


def _paragraph(text):
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [_text(text)]}}


def _heading2(text):
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [_text(text)]}}


def _heading3(text):
    return {"object": "block", "type": "heading_3", "heading_3": {"rich_text": [_text(text)]}}


def _bullet_rich(rich_texts):
    return {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": rich_texts}}


def _bullet(text, url=None):
    return _bullet_rich([_text(text, url)])


def _divider():
    return {"object": "block", "type": "divider", "divider": {}}


def build_blocks():
    asana = _load_json("briefing_asana.json")
    github = _load_json("briefing_github.json")
    onedrive = _load_json("briefing_onedrive.json")
    calendar = _load_json("briefing_calendar.json")
    orders = _load_json("briefing_orders.json")

    today = datetime.now().strftime("%Y-%m-%d")
    blocks = []

    # Asana
    blocks.append(_heading2("Asana"))
    overdue = asana.get("overdue", [])
    due_week = asana.get("due_this_week", [])
    new_tasks = asana.get("new_this_week", [])
    completed = asana.get("completed", [])
    workload = asana.get("workload", {})

    blocks.append(_paragraph(f"마감 초과: {len(overdue)}건 | 이번 주 마감: {len(due_week)}건 | 신규: {len(new_tasks)}건 | 완료: {len(completed)}건"))

    if overdue:
        blocks.append(_heading3("마감 초과"))
        for t in overdue:
            label = f"[{t['assignee']}] {t['name']} (D+{t.get('days_overdue',0)})"
            blocks.append(_bullet(label, url=t.get("url")))

    if due_week:
        blocks.append(_heading3("이번 주 마감"))
        for t in due_week:
            label = f"[{t['assignee']}] {t['name']} ({t.get('due_on','')})"
            blocks.append(_bullet(label, url=t.get("url")))

    if workload:
        blocks.append(_heading3("팀원별 업무 부하"))
        for member, load in workload.items():
            blocks.append(_bullet(
                f"{member}: 전체 {load['total']}개 | 초과 {load['overdue']}개 | 이번주 {load['due_this_week']}개"
            ))

    blocks.append(_divider())

    # Calendar
    events = calendar.get("events", [])
    blocks.append(_heading2("이번 주 일정"))
    if events:
        for e in events:
            start = e.get("start", "")
            date_str = start[:10]
            time_str = start[11:16] if len(start) > 10 else ""
            label = f"{date_str} {time_str}  {e.get('summary', '')}"
            # Google Calendar 링크 생성
            gcal_url = "https://calendar.google.com/calendar/r/week"
            blocks.append(_bullet(label, url=gcal_url))
    else:
        blocks.append(_paragraph("일정 없음"))
    blocks.append(_divider())

    # GitHub
    blocks.append(_heading2("GitHub 활동"))
    for repo in github.get("repos", []):
        if "error" not in repo:
            commits = repo.get("commit_count_7d", 0)
            last_push = repo.get("last_push", "")
            repo_url = repo.get("url", "")
            label = f"{repo['name']}: {commits} commits (최근 push: {last_push})"
            blocks.append(_bullet(label, url=repo_url))
            # 최근 커밋 목록 (활성 저장소만)
            for c in repo.get("recent_commits", [])[:3]:
                blocks.append(_bullet_rich([
                    _text(f"  └ {c['date']} "),
                    _text(c['message'][:60], url=f"{repo_url}/commit/{c['sha']}"),
                ]))
        else:
            blocks.append(_bullet(f"{repo['name']}: {repo['error']}"))
    blocks.append(_divider())

    # Orders
    pending = orders.get("pending", [])
    blocks.append(_heading2("시약 주문 현황"))
    blocks.append(_paragraph(f"대기 중: {len(pending)}건"))
    for o in pending:
        blocks.append(_bullet(f"{o.get('requester', '')} - {o.get('date_requested', '')}"))
    blocks.append(_divider())

    # OneDrive
    folders = onedrive.get("folders", {})
    blocks.append(_heading2("OneDrive 최근 변경 (7일)"))
    total_files = sum(len(v.get("recent_files", [])) for v in folders.values())
    blocks.append(_paragraph(f"총 {total_files}개 파일 변경"))
    for folder_name, folder_data in folders.items():
        recent = folder_data.get("recent_files", [])
        if recent:
            blocks.append(_heading3(folder_name))
            for f in recent[:5]:
                blocks.append(_bullet(f"{f.get('name', '')} ({f.get('modified', '')[:10]})"))
            if len(recent) > 5:
                blocks.append(_bullet(f"... 외 {len(recent)-5}개"))

    return blocks


def create_subpage():
    today = datetime.now().strftime("%Y-%m-%d")
    title = f"Weekly Briefing - {today}"

    blocks = build_blocks()

    # 100개 블록 제한으로 청크 분할
    def create_page_with_blocks(title, blocks):
        page_data = {
            "parent": {"page_id": PARENT_PAGE_ID},
            "properties": {
                "title": {"title": [{"type": "text", "text": {"content": title}}]}
            },
            "children": blocks[:100],
        }
        result = _notion_request("POST", "/pages", page_data)
        page_id = result["id"]

        # 100개 초과분 추가
        for i in range(100, len(blocks), 100):
            _notion_request("PATCH", f"/blocks/{page_id}/children", {"children": blocks[i:i+100]})

        return result

    result = create_page_with_blocks(title, blocks)
    url = result.get("url", "")
    print(f"[Notion] 서브페이지 생성 완료: {title}")
    print(f"[Notion] URL: {url}")
    return result


if __name__ == "__main__":
    create_subpage()
