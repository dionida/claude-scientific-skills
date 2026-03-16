"""Asana 태스크 수집 - 주간 브리핑용"""
import json
import sys
import io
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Windows cp949 환경에서 한글 출력 시 깨짐 방지
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import urllib.request
import urllib.error

TEMP_DIR = Path(r"C:\Users\Jahyun\.claude\briefing_temp")
OUTPUT_FILE = TEMP_DIR / "briefing_asana.json"

# secrets.json에서 토큰 로드
secrets = json.loads(Path("~/.claude/secrets.json").expanduser().read_text(encoding="utf-8"))
PAT = secrets["ASANA_PAT"]
BASE_URL = "https://app.asana.com/api/1.0"

TEAM_MGMT_GID = "1213473127047670"  # 팀원관리 프로젝트
WORKSPACE_GID = "1202946172929462"  # Ribose team 워크스페이스

PROJECTS = {
    "팀원관리": {
        "gid": TEAM_MGMT_GID,
        "section_gid": "1213415289172945",
    }
}

def _fetch_project_tasks(proj_gid):
    """Asana REST API로 프로젝트 태스크 조회"""
    url = f"{BASE_URL}/projects/{proj_gid}/tasks?opt_fields=name,completed,assignee.name,assignee.gid,due_on,created_at,permalink_url"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {PAT}",
            "Accept": "application/json"
        }
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("data", [])
    except Exception as e:
        print(f"[Asana API Error] {e}")
        return []

def _asana_post(path, data):
    """Asana API POST 요청"""
    url = f"{BASE_URL}{path}"
    body = json.dumps({"data": data}).encode("utf-8")
    req = urllib.request.Request(
        url, data=body,
        headers={"Authorization": f"Bearer {PAT}", "Accept": "application/json", "Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return True
    except Exception as e:
        print(f"[Asana POST Error] {path}: {e}")
        return False


def _add_to_team_mgmt(task_gid):
    """작업을 팀원관리 프로젝트에 추가 (알림 없음 - 프로젝트 멤버십 변경은 알림 미발송)"""
    return _asana_post(f"/tasks/{task_gid}/addProject", {"project": TEAM_MGMT_GID})


def _remove_from_team_mgmt(task_gid):
    """작업을 팀원관리 프로젝트에서 제거"""
    return _asana_post(f"/tasks/{task_gid}/removeProject", {"project": TEAM_MGMT_GID})


def _get_all_workspace_projects():
    """워크스페이스의 모든 프로젝트 GID 목록 반환"""
    url = f"{BASE_URL}/workspaces/{WORKSPACE_GID}/projects?opt_fields=gid,name&limit=100"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {PAT}", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("data", [])
    except Exception as e:
        print(f"[Asana Projects Error] {e}")
        return []


def sync_team_mgmt():
    """
    모든 프로젝트에서 미완료 작업 → 팀원관리로 추가
    팀원관리에 있는 완료 작업 → 팀원관리에서 제거
    """
    print("[Asana Sync] 팀원관리 동기화 시작...")

    # 1. 팀원관리 현재 미완료 작업 목록
    url = f"{BASE_URL}/projects/{TEAM_MGMT_GID}/tasks?opt_fields=gid,completed&limit=100"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {PAT}", "Accept": "application/json"})
    with urllib.request.urlopen(req) as resp:
        current_tasks = json.loads(resp.read().decode("utf-8")).get("data", [])

    current_gids = {t["gid"] for t in current_tasks}
    completed_in_mgmt = {t["gid"] for t in current_tasks if t.get("completed")}

    # 2. 완료된 작업을 팀원관리에서 제거
    removed = 0
    for gid in completed_in_mgmt:
        if _remove_from_team_mgmt(gid):
            removed += 1

    # 3. 모든 프로젝트에서 미완료 작업 수집 → 팀원관리에 추가
    all_projects = _get_all_workspace_projects()
    added = 0
    for proj in all_projects:
        if proj["gid"] == TEAM_MGMT_GID:
            continue
        tasks = _fetch_project_tasks(proj["gid"])
        for t in tasks:
            if not t.get("completed") and t["gid"] not in current_gids:
                if _add_to_team_mgmt(t["gid"]):
                    added += 1
                    current_gids.add(t["gid"])

    print(f"[Asana Sync] 완료: 추가 {added}개, 제거(완료) {removed}개")
    return added, removed


def _mark_task_completed(task_gid):
    """작업을 완료로 표시"""
    url = f"{BASE_URL}/tasks/{task_gid}"
    data = json.dumps({"data": {"completed": True}}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {PAT}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        },
        method="PUT"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return True
    except Exception as e:
        print(f"[Asana Mark Complete Error] {e}")
        return False

def collect():
    today = datetime.now(timezone.utc).date()
    week_end = today + timedelta(days=7)
    week_start = today - timedelta(days=7)

    results = {
        "overdue": [],
        "due_this_week": [],
        "new_this_week": [],
        "completed": [],
        "collected_at": str(today)
    }

    for proj_name, proj_config in PROJECTS.items():
        try:
            proj_gid = proj_config["gid"] if isinstance(proj_config, dict) else proj_config
            tasks = _fetch_project_tasks(proj_gid)

            for t in tasks:
                due = t.get("due_on")
                created = t.get("created_at", "")[:10] if t.get("created_at") else None
                name = t.get("name", "")
                assignee = t.get("assignee", {}).get("name", "미배정") if t.get("assignee") else "미배정"
                url = t.get("permalink_url") or f"https://app.asana.com/0/0/{t['gid']}/f"
                task_gid = t.get("gid")
                completed = t.get("completed", False)

                # 마감일 없거나 미배정/윤주 할당 작업 제외
                if not due:
                    continue
                if assignee == "미배정" or "윤주" in assignee:
                    continue

                item = {
                    "gid": task_gid,
                    "name": name,
                    "assignee": assignee,
                    "due_on": due,
                    "url": url,
                    "project": proj_name
                }

                if completed:
                    results["completed"].append(item)
                    continue

                if due:
                    due_date = datetime.strptime(due, "%Y-%m-%d").date()
                    if due_date < today:
                        item["days_overdue"] = (today - due_date).days
                        results["overdue"].append(item)
                    elif due_date <= week_end:
                        item["days_until"] = (due_date - today).days
                        results["due_this_week"].append(item)

                if created and created >= str(week_start):
                    results["new_this_week"].append(item)

        except Exception as e:
            results[f"error_{proj_name}"] = str(e)

    # 팀원별 업무 부하 계산
    workload = {}
    all_tasks = results["overdue"] + results["due_this_week"] + results["new_this_week"]
    # 중복 제거 (gid 기준)
    seen = set()
    unique_tasks = []
    for t in all_tasks:
        if t["gid"] not in seen:
            seen.add(t["gid"])
            unique_tasks.append(t)

    for t in unique_tasks:
        member = t["assignee"]
        if member not in workload:
            workload[member] = {"total": 0, "overdue": 0, "due_this_week": 0}
        workload[member]["total"] += 1
        if t in results["overdue"]:
            workload[member]["overdue"] += 1
        elif t in results["due_this_week"]:
            workload[member]["due_this_week"] += 1

    results["workload"] = workload

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Asana] done: overdue={len(results['overdue'])}, due_this_week={len(results['due_this_week'])}, new={len(results['new_this_week'])}, completed={len(results['completed'])}")
    if workload:
        print("[Asana] Workload:")
        for member, load in workload.items():
            print(f"  {member}: total={load['total']}, overdue={load['overdue']}, due_this_week={load['due_this_week']}")
    print(f"saved: {OUTPUT_FILE}")

if __name__ == "__main__":
    sync_team_mgmt()
    collect()
