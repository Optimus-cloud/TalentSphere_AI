import os

replacements = {
    "@ust.com": "@talentsphere.ai",
    "ust.com": "talentsphere.ai",
    "UST Global": "TalentSphere AI",
    "UST Workforce AI": "TalentSphere AI",
    "ust-workforce": "talentsphere-workforce",
    "UST Internal Innovation": "Internal Innovation",
    "UST_SECRET_KEY": "TALENTSPHERE_SECRET_KEY",
    "UST": "TalentSphere AI"  # general fallback for titles
}

files_to_update = [
    "backend/app/core/config.py",
    "backend/app/main.py",
    "backend/app/db/seed.py",
    "backend/app/api/endpoints/auth.py",
    "backend/app/api/endpoints/projects.py",
    "backend/tests/conftest.py",
    "frontend/src/components/Login.tsx",
    "frontend/src/App.tsx",
    "frontend/src/components/Profile.tsx",
    "frontend/src/components/Matching.tsx",
    "docker-compose.yml",
    "README.md",
    "docs/srs.md",
    "docs/hld.md",
    "docs/lld.md",
    "docs/database_design.md",
    "docs/api_documentation.md",
    "docs/interview_preparation.md",
    "docs/resume_bullet_points.md",
    "walkthrough.md"
]

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for rel_path in files_to_update:
    abs_path = os.path.join(root_dir, rel_path)
    if os.path.exists(abs_path):
        print(f"Updating: {rel_path}")
        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        original_content = content
        for k, v in replacements.items():
            content = content.replace(k, v)
            
        if content != original_content:
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  Successfully renamed references in {rel_path}")
        else:
            print(f"  No changes needed in {rel_path}")
    else:
        print(f"File not found: {rel_path}")

print("Global renaming script complete!")
