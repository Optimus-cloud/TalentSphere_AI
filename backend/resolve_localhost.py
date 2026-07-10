import os

files_to_update = [
    "frontend/src/components/Login.tsx",
    "frontend/src/App.tsx",
    "frontend/src/components/Dashboard.tsx",
    "frontend/src/components/Matching.tsx",
    "frontend/src/components/Profile.tsx",
    "frontend/src/components/Projects.tsx",
    "frontend/src/components/Reports.tsx"
]

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for rel_path in files_to_update:
    abs_path = os.path.join(root_dir, rel_path)
    if os.path.exists(abs_path):
        print(f"Resolving localhost in: {rel_path}")
        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        original_content = content
        # Replace localhost:8000 with 127.0.0.1:8000
        content = content.replace("http://localhost:8000", "http://127.0.0.1:8000")
        
        if content != original_content:
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  Successfully forced IPv4 in {rel_path}")
        else:
            print(f"  No changes needed in {rel_path}")
    else:
        print(f"File not found: {rel_path}")

print("Localhost resolution script complete!")
