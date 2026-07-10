import React, { useEffect, useState } from 'react';

interface ProfileProps {
  token: string;
}

export const Profile: React.FC<ProfileProps> = ({ token }) => {
  const [profile, setProfile] = useState<any>(null);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [skillsCatalog, setSkillsCatalog] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [parseResult, setParseResult] = useState<any>(null);

  // Skill form states
  const [selectedSkillId, setSelectedSkillId] = useState('');
  const [proficiency, setProficiency] = useState('Intermediate');
  const [expYears, setExpYears] = useState('1.0');

  const headers = { 'Authorization': `Bearer ${token}` };

  const fetchProfileData = async () => {
    setLoading(true);
    try {
      // 1. Fetch Me
      const meRes = await fetch('http://127.0.0.1:8000/api/v1/auth/me', { headers });
      if (meRes.ok) {
        const meData = await meRes.json();
        setProfile(meData);
      }
      
      // 2. Fetch Notifications
      const notifRes = await fetch('http://127.0.0.1:8000/api/v1/notifications/', { headers });
      if (notifRes.ok) {
        setNotifications(await notifRes.json());
      }

      // 3. Query all skills from database to populate catalog
      // Wait, we need to list skills. We can fetch them. Let's make sure we have a way.
      // Wait, we didn't write an explicit skill list endpoint earlier. But we can fetch departments
      // or we can query skills. Wait, is there a skill list endpoint? We did not write a separate skills router
      // but in models.py we have a Skills table. We can add a quick query for skills in the employees router
      // or check departments. Wait! We can retrieve skills by hitting '/api/v1/employees/skills' or we can add
      // a simple skill list endpoint in the backend. Let's look at the seed data: we seeded skills in Phase 1.
      // Let's check: we can fetch projects or departments.
      // Wait, let's create a small endpoint in the backend in employees.py or projects.py to return all skills!
      // Or we can just seed them in the frontend dropdown since we know the seeded list, but querying the DB is much better.
      // Let's check: did we create any endpoint to list skills?
      // Looking at `api.py`, we registered: auth, employees, projects, departments, matching.
      // Let's add a GET `/api/v1/employees/skills/catalog` or `/api/v1/projects/skills` or a separate skills router!
      // Actually, we can add a GET `/api/v1/departments/skills` or `/api/v1/employees/skills` (or add it in `employees.py` as a general endpoint).
      // Let's check `employees.py` endpoints:
      // - GET `/` (list employees)
      // - POST `/` (create employee)
      // - GET `/{id}` (get employee by id)
      // - POST `/{id}/skills` (add or update employee skill)
      // Yes! We can add a GET `/skills` endpoint in the employees.py router that returns all skills in the DB.
      // Let's do that in a follow-up or write the frontend to gracefully handle skills list by fallback, or we can add the GET `/skills` endpoint in `employees.py`.
      // Let's write the frontend fetching `http://127.0.0.1:8000/api/v1/employees/skills/catalog` (we'll add this endpoint to `employees.py` in a moment to make it fully clean!).
      const skillCatalogRes = await fetch('http://127.0.0.1:8000/api/v1/employees/skills/catalog', { headers });
      if (skillCatalogRes.ok) {
        setSkillsCatalog(await skillCatalogRes.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProfileData();
  }, [token]);

  const handleResumeUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    
    const file = files[0];
    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);
    setParseResult(null);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/v1/matching/parse-resume', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });

      if (!res.ok) throw new Error("Resume parse error");
      const data = await res.json();
      setParseResult(data);

      // If skills are matched, automatically sync them to profile!
      if (data.matched_skills && data.matched_skills.length > 0 && profile) {
        // Auto-assign the first 3 matched skills as intermediate level for demonstration
        for (const skill of data.matched_skills.slice(0, 4)) {
          await fetch(`http://127.0.0.1:8000/api/v1/employees/${profile.id}/skills`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
              skill_id: skill.id,
              proficiency_level: "Intermediate",
              experience_years: data.experience_years
            })
          });
        }
        // Refresh profile
        fetchProfileData();
      }
    } catch (err) {
      console.error(err);
      alert("Failed to parse resume. Ensure file size and types are valid.");
    } finally {
      setUploading(false);
    }
  };

  const handleAddSkillSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedSkillId || !profile) return;

    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/employees/${profile.id}/skills`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          skill_id: parseInt(selectedSkillId),
          proficiency_level: proficiency,
          experience_years: parseFloat(expYears)
        })
      });

      if (res.ok) {
        setSelectedSkillId('');
        // Refresh profile
        const meRes = await fetch('http://127.0.0.1:8000/api/v1/auth/me', { headers });
        if (meRes.ok) setProfile(await meRes.json());
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleNotificationRead = async (id: number) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/notifications/${id}/read`, {
        method: 'PUT',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        // Refresh notifications
        const notifRes = await fetch('http://127.0.0.1:8000/api/v1/notifications/', { headers });
        if (notifRes.ok) setNotifications(await notifRes.json());
      }
    } catch (err) {
      console.error(err);
    }
  };

  if (loading || !profile) {
    return (
      <div className="flex h-96 items-center justify-center">
        <svg className="h-10 w-10 animate-spin text-lime-400" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      </div>
    );
  }

  return (
    <div className="space-y-8 text-slate-100">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white">Employee Professional Profile</h2>
        <p className="text-slate-400">Configure your skills inventory, upload resumes, and review assignments.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* User Card */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md space-y-6">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-lime-400/10 text-lime-400 border border-purple-500/25 flex items-center justify-center text-2xl font-bold">
              {profile.first_name[0]}{profile.last_name[0]}
            </div>
            <div>
              <h3 className="text-xl font-bold text-white">{profile.first_name} {profile.last_name}</h3>
              <p className="text-sm text-slate-400">{profile.role}</p>
              <p className="text-xs text-slate-500">{profile.email}</p>
            </div>
          </div>
          
          <div className="border-t border-slate-800 pt-4 space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">Overall Experience</span>
              <span className="text-white font-semibold">{profile.experience_years} years</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Department</span>
              <span className="text-white font-semibold">{profile.department?.name || 'N/A'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Status</span>
              <span className={`font-semibold ${
                profile.availability_status === 'Available' ? 'text-emerald-400' :
                profile.availability_status === 'Partially Allocated' ? 'text-amber-400' : 'text-rose-400'
              }`}>{profile.availability_status}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Manager</span>
              <span className="text-slate-300">{profile.manager ? `${profile.manager.first_name} ${profile.manager.last_name}` : 'None'}</span>
            </div>
          </div>
          
          {/* Upload Resume Card */}
          <div className="border-t border-slate-800 pt-6">
            <h4 className="text-sm font-semibold text-white mb-3">AI Resume Parser</h4>
            <div className="rounded-lg border border-dashed border-slate-700 bg-slate-950/40 p-4 text-center">
              <input 
                type="file" 
                id="resume" 
                className="hidden" 
                accept=".pdf,.docx,.doc,.txt"
                onChange={handleResumeUpload}
                disabled={uploading}
              />
              <label htmlFor="resume" className="cursor-pointer block">
                <svg xmlns="http://www.w3.org/2000/svg" className="mx-auto h-8 w-8 text-slate-500 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
                <span className="text-xs text-lime-400 font-semibold">{uploading ? 'Parsing File...' : 'Upload PDF/Docx Resume'}</span>
                <p className="text-[10px] text-slate-500 mt-1">AI matches skills to your profile instantly.</p>
              </label>
            </div>
            
            {parseResult && (
              <div className="mt-4 rounded-lg bg-slate-950 p-3 text-xs space-y-2">
                <p className="text-emerald-400 font-bold">Successfully Parsed!</p>
                <p><span className="text-slate-500">Extracted Exp:</span> {parseResult.experience_years} years</p>
                <p><span className="text-slate-500">Skills Found:</span> {parseResult.matched_skills.map((s: any) => s.name).join(', ') || 'None'}</p>
              </div>
            )}
          </div>
        </div>

        {/* Skills Management */}
        <div className="lg:col-span-2 rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-4">
            <h3 className="text-xl font-bold text-white">Skills Inventory</h3>
            <span className="rounded-full bg-lime-400/10 px-2.5 py-0.5 text-xs font-semibold text-lime-400 border border-purple-500/10">
              {profile.skills.length} Skills Registered
            </span>
          </div>

          {/* Add Skill Form */}
          <form onSubmit={handleAddSkillSubmit} className="grid gap-4 sm:grid-cols-3 bg-slate-950/40 p-4 rounded-xl border border-slate-800/60">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Select Skill</label>
              <select
                required
                value={selectedSkillId}
                onChange={(e) => setSelectedSkillId(e.target.value)}
                className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:border-purple-500 focus:outline-none"
              >
                <option value="">-- Choose Skill --</option>
                {skillsCatalog.map((sk) => (
                  <option key={sk.id} value={sk.id}>{sk.name} ({sk.category})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Proficiency Level</label>
              <select
                value={proficiency}
                onChange={(e) => setProficiency(e.target.value)}
                className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:border-purple-500 focus:outline-none"
              >
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Expert">Expert</option>
                <option value="Master">Master</option>
              </select>
            </div>
            <div className="flex items-end gap-2">
              <div className="flex-1">
                <label className="block text-xs text-slate-400 mb-1">Experience (Yrs)</label>
                <input
                  type="number"
                  step="0.5"
                  min="0"
                  required
                  value={expYears}
                  onChange={(e) => setExpYears(e.target.value)}
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:border-purple-500 focus:outline-none"
                />
              </div>
              <button
                type="submit"
                className="rounded-lg bg-purple-600 px-4 py-2 text-xs font-semibold text-white hover:bg-purple-500 focus:outline-none h-[34px]"
              >
                Add
              </button>
            </div>
          </form>

          {/* Skills Grid */}
          <div className="grid gap-4 sm:grid-cols-2">
            {profile.skills.length > 0 ? (
              profile.skills.map((es: any) => (
                <div key={es.skill_id} className="rounded-lg border border-slate-800 bg-slate-950/20 p-4 flex items-center justify-between">
                  <div>
                    <h4 className="font-bold text-white text-sm">{es.skill.name}</h4>
                    <p className="text-xs text-slate-500 mt-0.5">{es.skill.category} • {es.experience_years} years experience</p>
                  </div>
                  <div>
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-semibold ${
                      es.proficiency_level === 'Master' ? 'bg-purple-500/10 text-purple-400 border border-purple-500/20' :
                      es.proficiency_level === 'Expert' ? 'bg-purple-500/10 text-lime-400 border border-purple-500/20' :
                      es.proficiency_level === 'Intermediate' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                      'bg-slate-500/10 text-slate-400 border border-slate-500/20'
                    }`}>
                      {es.proficiency_level}
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-500 py-12 text-center col-span-2">No skills registered. Upload your resume or add them manually.</p>
            )}
          </div>
        </div>
      </div>

      {/* Notifications Panel */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
        <h3 className="text-xl font-bold text-white mb-4">Inbox Alerts</h3>
        <div className="space-y-4 max-h-72 overflow-y-auto pr-2">
          {notifications.length > 0 ? (
            notifications.map((n) => (
              <div key={n.id} className={`rounded-lg border border-slate-800/80 p-4 flex items-start justify-between ${
                n.is_read ? 'bg-slate-950/20' : 'bg-slate-900 border-l-2 border-l-blue-500'
              }`}>
                <div>
                  <h4 className="font-semibold text-white text-sm">{n.title}</h4>
                  <p className="text-xs text-slate-400 mt-1">{n.message}</p>
                  <p className="text-[10px] text-slate-500 mt-2">{new Date(n.created_at).toLocaleString()}</p>
                </div>
                {!n.is_read && (
                  <button 
                    onClick={() => handleNotificationRead(n.id)}
                    className="text-xs text-lime-400 font-semibold hover:text-blue-300"
                  >
                    Mark read
                  </button>
                )}
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500 text-center py-8">Inbox is empty.</p>
          )}
        </div>
      </div>
    </div>
  );
};
