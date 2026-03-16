#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import requests
from pathlib import Path

# Load secrets
secrets_path = Path.home() / ".claude" / "secrets.json"
with open(secrets_path, 'r', encoding='utf-8') as f:
    secrets = json.load(f)

ASANA_PAT = secrets['ASANA_PAT']
TASK_ID = "1213473416262071"

headers = {
    "Authorization": f"Bearer {ASANA_PAT}",
    "Content-Type": "application/json"
}

url = f"https://app.asana.com/api/1.0/tasks/{TASK_ID}"

data = {
    "data": {
        "completed": True
    }
}

response = requests.put(url, headers=headers, json=data)

if response.status_code == 200:
    print(f"[OK] Task {TASK_ID} completed successfully")
else:
    print(f"[ERROR] Failed: {response.status_code}")
    print(response.text)
