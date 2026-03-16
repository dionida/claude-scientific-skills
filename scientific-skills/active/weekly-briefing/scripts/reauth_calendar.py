"""Google Calendar OAuth 2.0 인증 - 초기 설정"""
import json
import sys
import io
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

# Windows cp949 환경 한글 처리
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# 설정
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
CREDS_FILE = Path("~/.claude/gcal_credentials.json").expanduser()
TOKEN_FILE = Path("~/.claude/gcal_token.json").expanduser()

def auth():
    """Google Calendar 인증"""
    if not CREDS_FILE.exists():
        print(f"[ERROR] {CREDS_FILE} not found")
        print("\nGoogle Cloud Console에서 credentials.json을 다운로드하고")
        print(f"다음 경로에 저장하세요:\n  {CREDS_FILE}")
        return False

    print("[INFO] Google Calendar 인증 시작...")
    print("[INFO] 브라우저가 자동으로 열립니다\n")

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
    creds = flow.run_local_server(port=0)

    # 토큰 저장
    token_data = {
        "access_token": creds.token,
        "refresh_token": creds.refresh_token,
        "scope": SCOPES,
        "token_type": "Bearer",
        "expiry_date": int(creds.expiry.timestamp() * 1000) if creds.expiry else 0,
    }

    TOKEN_FILE.write_text(json.dumps(token_data, indent=2), encoding="utf-8")
    print(f"\n[SUCCESS] 인증 완료!")
    print(f"[INFO] 토큰 저장: {TOKEN_FILE}")

if __name__ == "__main__":
    auth()
