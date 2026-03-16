#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 분류별 스킬 정의
CATEGORIES = {
    "🔧 Meta-Skills (통합)": [
        "code-quality",
        "research-ideation",
        "lab-data-analysis",
        "publication-figures",
        "stats-workflow",
        "manuscript-pipeline",
    ],
    "🔍 검색 & 문헌": [
        "literature-review",
        "research-lookup",
        "research-assistant",
        "gdrive",
        "onedrive",
        "parallel-web",
        "perplexity-search",
        "pubmed-database",
        "openalex-database",
    ],
    "👥 팀관리 & 협업": [
        "asana-extended-api",
        "asana-manager",
        "team-dashboard",
        "weekly-briefing",
        "agent-guardian",
        "git-workflow-manager",
        "notion-logger",
    ],
    "📊 고급 분석": [
        "biopython",
        "bioservices",
        "pymc",
        "pymoo",
        "sympy",
        "statsmodels",
        "scikit-learn",
    ],
    "🧪 도메인 특화": [
        "kinetic-bo-pipeline",
        "kinetic-data-prep",
        "kinetic-global-fit",
        "bo-mpsp-optimize",
        "cascade-method-reader",
        "primer-design",
        "experiment-hub",
        "lab-equipment-check",
        "conda-env-manager",
        "get-available-resources",
    ],
    "📁 문서 & 파일": [
        "pdf",
        "pptx",
        "docx",
        "xlsx",
        "markitdown",
        "markdown-mermaid-writing",
        "md-task-builder",
    ],
    "🎨 시각화 & 생성": [
        "generate-image",
        "journal-presentation-maker",
    ],
    "🔬 연구 도구": [
        "reference-surveyor",
        "scholar-evaluation",
        "improvement-analyzer",
        "research-grants",
        "bgpt-paper-search",
        "skill-developer",
        "update-skills",
    ],
    "💡 기타": [
        "offer-k-dense-web",
    ],
}

# 실제 active 폴더 확인
active_dir = Path("c:/Users/Jahyun/claude-scientific-skills/scientific-skills/active")
actual_skills = {d.name for d in active_dir.iterdir() if d.is_dir()}

print("=" * 70)
print("📚 Active Skills 분류 (50개)")
print("=" * 70)

total = 0
missing = []
extra = []

for category, skills in CATEGORIES.items():
    print(f"\n{category}")
    print("-" * 70)
    for skill in sorted(skills):
        status = "✓" if skill in actual_skills else "✗"
        print(f"  {status} {skill}")
        total += 1
        if skill not in actual_skills:
            missing.append(skill)

# 미분류 스킬 확인
categorized = set()
for skills in CATEGORIES.values():
    categorized.update(skills)

extra = actual_skills - categorized
if extra:
    print(f"\n❓ 미분류")
    print("-" * 70)
    for skill in sorted(extra):
        print(f"  ? {skill}")
        total += 1

print("\n" + "=" * 70)
print(f"합계: {len(actual_skills)}/{total} 스킬")
if missing:
    print(f"⚠  Missing: {len(missing)}")
if extra:
    print(f"?  Unclassified: {len(extra)}")
print("=" * 70)
