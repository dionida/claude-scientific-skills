#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""과학 스킬 디렉토리 정리 - active/deprecated/inactive 구분"""

import os
import sys
import shutil
from pathlib import Path

# Windows UTF-8 출력 설정
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 활성화 스킬 (현재 사용 중)
ACTIVE_SKILLS = {
    # Meta-skills (통합)
    "code-quality",
    "research-ideation",
    "lab-data-analysis",
    "publication-figures",
    "stats-workflow",
    "manuscript-pipeline",

    # 검색/문헌
    "literature-review",
    "research-lookup",
    "research-assistant",
    "gdrive",
    "onedrive",
    "parallel-web",
    "perplexity-search",
    "pubmed-database",
    "openalex-database",

    # 팀관리/Git
    "asana-extended-api",
    "asana-manager",
    "team-dashboard",
    "weekly-briefing",
    "agent-guardian",
    "git-workflow-manager",

    # 고급분석
    "biopython",
    "bioservices",
    "pymc",
    "pymoo",
    "sympy",
    "statsmodels",
    "scikit-learn",

    # 도메인특화
    "kinetic-bo-pipeline",
    "primer-design",
    "experiment-hub",
    "conda-env-manager",
    "get-available-resources",

    # 기타 유지
    "pdf",
    "pptx",
    "docx",
    "xlsx",
    "markitdown",
    "markdown-mermaid-writing",
    "md-task-builder",
    "journal-presentation-maker",
    "reference-surveyor",
    "scholar-evaluation",
    "improvement-analyzer",
    "offer-k-dense-web",
    "generate-image",
    "notion-logger",
    "research-grants",
    "kinetic-data-prep",
    "kinetic-global-fit",
    "bo-mpsp-optimize",
    "cascade-method-reader",
    "bgpt-paper-search",
    "lab-equipment-check",
    "skill-developer",
    "update-skills",
}

# 통합된 스킬 (deprecated - active에서 대체됨)
DEPRECATED_SKILLS = {
    # code-quality로 통합
    "code-excellence",
    "code-implementer",
    "code-validator",
    "solid-principles",

    # research-ideation으로 통합
    "scientific-brainstorming",
    "scientific-critical-thinking",
    "hypothesis-generation",
    "research-discussion",
    "research-commons",

    # lab-data-analysis로 통합
    "msds-lookup",
    "exploratory-data-analysis",
    "lab-eda",

    # publication-figures로 통합
    "scientific-schematics",
    "scientific-visualization",
    "matplotlib",
    "lab-viz",

    # stats-workflow로 통합
    "seaborn",
    "statistical-analysis",

    # manuscript-pipeline으로 통합
    "manuscript-writer",
    "scientific-writing",
    "peer-review",
}

# 비활성화 스킬 (사용 빈도 낮음/마이그레이션 필요)
INACTIVE_SKILLS = {
    "pyopenms",  # 명시적 비활성화
}

def organize_skills():
    """스킬 폴더를 활성화/비활성화/통합으로 분류"""

    skills_dir = Path(__file__).parent / "scientific-skills"
    active_dir = skills_dir / "active"
    deprecated_dir = skills_dir / "deprecated"
    inactive_dir = skills_dir / "inactive"

    # 이미 생성된 폴더는 스킵
    for d in [active_dir, deprecated_dir, inactive_dir]:
        if not d.exists():
            d.mkdir(exist_ok=True)

    moved_count = {"active": 0, "deprecated": 0, "inactive": 0}
    skipped = []

    for item in skills_dir.iterdir():
        if not item.is_dir():
            continue

        # 이미 생성된 폴더는 스킵
        if item.name in ["active", "deprecated", "inactive"]:
            continue

        skill_name = item.name

        # 활성화 스킬
        if skill_name in ACTIVE_SKILLS:
            dest = active_dir / skill_name
            if not dest.exists():
                shutil.move(str(item), str(dest))
                moved_count["active"] += 1
                print(f"✓ {skill_name} → active/")

        # 통합된 스킬
        elif skill_name in DEPRECATED_SKILLS:
            dest = deprecated_dir / skill_name
            if not dest.exists():
                shutil.move(str(item), str(dest))
                moved_count["deprecated"] += 1
                print(f"⚠ {skill_name} → deprecated/ (통합됨)")

        # 명시적 비활성화
        elif skill_name in INACTIVE_SKILLS:
            dest = inactive_dir / skill_name
            if not dest.exists():
                shutil.move(str(item), str(dest))
                moved_count["inactive"] += 1
                print(f"✗ {skill_name} → inactive/ (비활성화)")

        # 분류되지 않은 스킬
        else:
            dest = inactive_dir / skill_name
            if not dest.exists():
                shutil.move(str(item), str(dest))
                moved_count["inactive"] += 1
                print(f"? {skill_name} → inactive/ (미분류)")
            skipped.append(skill_name)

    print("\n" + "="*50)
    print(f"✓ Active:     {moved_count['active']:3d} 개")
    print(f"⚠ Deprecated: {moved_count['deprecated']:3d} 개 (통합됨)")
    print(f"✗ Inactive:   {moved_count['inactive']:3d} 개")
    print("="*50)

    if skipped:
        print(f"\n미분류된 {len(skipped)}개 스킬을 inactive/로 이동:")
        for s in sorted(skipped)[:10]:
            print(f"  - {s}")
        if len(skipped) > 10:
            print(f"  ... 외 {len(skipped)-10}개")

if __name__ == "__main__":
    organize_skills()
