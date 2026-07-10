import os

replacements = {
    # 1. Background blobs color update
    "bg-blue-500/30": "bg-purple-600/25",
    "bg-purple-500/30": "bg-lime-500/25",
    "bg-pink-500/20": "bg-fuchsia-500/15",
    
    # 2. General colors (Blue -> Lime or Purple)
    "bg-blue-600/10 text-blue-400 border border-blue-500/10": "bg-lime-400/10 text-lime-400 border border-lime-400/20",
    "bg-blue-600/10 text-blue-500 mb-3 border border-blue-500/20": "bg-lime-500/10 text-lime-400 mb-3 border border-lime-500/20",
    "bg-blue-600/10": "bg-lime-400/10",
    "bg-blue-600": "bg-purple-600",
    "bg-blue-500": "bg-purple-500",
    "hover:bg-blue-500": "hover:bg-purple-500",
    "text-blue-500": "text-lime-400",
    "text-blue-400": "text-lime-400",
    "text-blue-600": "text-purple-400",
    "border-blue-500/10": "border-purple-500/10",
    "border-blue-500/20": "border-purple-500/20",
    "border-blue-500": "border-purple-500",
    
    # 3. Button specific overrides (Make primary buttons Lime with dark text for cyberpunk contrast)
    "bg-blue-600 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-blue-500 focus:outline-none": "bg-lime-400 px-4 py-2.5 text-xs font-bold text-slate-950 transition hover:bg-lime-300 focus:outline-none",
    "bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-500 focus:outline-none": "bg-lime-400 px-4 py-2.5 text-sm font-bold text-slate-950 transition hover:bg-lime-300 focus:outline-none",
    "bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-500 transition": "bg-lime-400 px-6 py-2.5 text-sm font-bold text-slate-950 hover:bg-lime-300 transition",
    "bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500 transition": "bg-lime-400 px-4 py-2 text-sm font-bold text-slate-950 hover:bg-lime-300 transition",
    "bg-blue-600 border-blue-500 text-white": "bg-lime-400 border-lime-400 text-slate-950 font-bold",
    
    # 4. Focus rings
    "focus:border-blue-500": "focus:border-lime-400",
    "focus:ring-blue-500/50": "focus:ring-lime-400/50",
    "focus:ring-blue-500": "focus:ring-lime-400",
    
    # 5. Charts stroke / fill updates (Recharts)
    'stroke="#3b82f6"': 'stroke="#a3e635"',  # Blue -> Lime Green
    'fill="#3b82f6"': 'fill="#a3e635"',
    'stroke="#60a5fa"': 'stroke="#c084fc"',  # Light Blue -> Light Purple
    'fill="#60a5fa"': 'fill="#c084fc"',
    'stroke="#1e3a8a"': 'stroke="#581c87"',  # Dark Blue -> Dark Purple
    'fill="#1e3a8a"': 'fill="#581c87"',
}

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

# Apply replacements
for rel_path in files_to_update:
    abs_path = os.path.join(root_dir, rel_path)
    if os.path.exists(abs_path):
        print(f"Applying theme to: {rel_path}")
        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        original_content = content
        
        # Apply standard replacements
        for k, v in replacements.items():
            content = content.replace(k, v)
            
        # Add cyber-card classes to standard components where suitable
        # (e.g. wrapper grid boxes in matching cards or KPI dashboards)
        content = content.replace('rounded-xl border border-slate-800 bg-slate-900/40 p-6', 'rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card')
        content = content.replace('rounded-xl border border-slate-800 bg-slate-900/60 p-6', 'rounded-xl border border-slate-800 bg-slate-900/60 p-6 cyber-card')
        content = content.replace('rounded-xl border border-slate-800 bg-slate-900/40 p-4', 'rounded-xl border border-slate-800 bg-slate-900/40 p-4 cyber-card')
        
        if content != original_content:
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  Successfully applied cyberpunk theme to {rel_path}")
        else:
            print(f"  No changes needed or already applied in {rel_path}")
    else:
        print(f"File not found: {rel_path}")

print("Theme change execution complete!")
