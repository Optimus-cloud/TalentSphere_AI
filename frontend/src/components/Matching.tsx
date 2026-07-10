import React, { useEffect, useState } from 'react';

interface MatchingProps {
  token: string;
}

export const Matching: React.FC<MatchingProps> = ({ token }) => {
  const [activeTab, setActiveTab] = useState<'simulator' | 'search'>('simulator');
  const [projects, setProjects] = useState<any[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState('');
  
  // AI recommendations outcome
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [matchingLoading, setMatchingLoading] = useState(false);

  // Semantic search states
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [searchLoading, setSearchLoading] = useState(false);

  const headers = { 'Authorization': `Bearer ${token}` };

  useEffect(() => {
    // Fetch projects catalog for simulator dropdown
    fetch('http://127.0.0.1:8000/api/v1/projects/', { headers })
      .then(res => res.ok ? res.json() : [])
      .then(data => setProjects(data))
      .catch(err => console.error(err));
  }, [token]);

  const handleRunMatching = async () => {
    if (!selectedProjectId) return;
    setMatchingLoading(true);
    setRecommendations([]);

    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/matching/recommend?project_id=${selectedProjectId}`, { headers });
      if (res.ok) {
        setRecommendations(await res.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setMatchingLoading(false);
    }
  };

  const handleSearchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    setSearchLoading(true);
    setSearchResults([]);

    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/matching/search?q=${encodeURIComponent(searchQuery)}`, { headers });
      if (res.ok) {
        setSearchResults(await res.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setSearchLoading(false);
    }
  };

  const handleQuickAllocate = async (empId: number, projId: number) => {
    // Prompt role and confirm
    const roleInput = prompt("Enter assignment role for this candidate (e.g. Senior Backend Engineer):", "AI Development Specialist");
    if (!roleInput) return;

    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/projects/${projId}/assignments`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          project_id: projId,
          employee_id: empId,
          assigned_role: roleInput,
          // Fetch dates dynamically or set defaults
          start_date: new Date().toISOString().split('T')[0],
          end_date: new Date(Date.now() + 1000 * 60 * 60 * 24 * 90).toISOString().split('T')[0], // 90 days default
          allocation_percentage: 100,
          status: 'Approved'
        })
      });

      if (res.ok) {
        alert("Resource allocated and utilization updated successfully!");
        // Refresh matching
        handleRunMatching();
      } else {
        const err = await res.json();
        alert(`Failed to allocate resource: ${err.detail}`);
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-8 text-slate-100">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white">AI Matching & Semantic Search</h2>
        <p className="text-slate-400">Semantic skill-profile matching algorithms, skill gap analysts, and natural language query systems.</p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-800">
        <button
          onClick={() => setActiveTab('simulator')}
          className={`px-6 py-3 text-sm font-semibold border-b-2 transition ${
            activeTab === 'simulator' 
              ? 'border-purple-500 text-lime-400 font-bold' 
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          AI Match Simulator
        </button>
        <button
          onClick={() => setActiveTab('search')}
          className={`px-6 py-3 text-sm font-semibold border-b-2 transition ${
            activeTab === 'search' 
              ? 'border-purple-500 text-lime-400 font-bold' 
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Natural Language Semantic Search
        </button>
      </div>

      {/* Tab: Simulator */}
      {activeTab === 'simulator' && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md flex flex-col sm:flex-row sm:items-end gap-4">
            <div className="flex-1">
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">Select Project Target</label>
              <select
                value={selectedProjectId}
                onChange={(e) => setSelectedProjectId(e.target.value)}
                className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2.5 text-sm text-white focus:border-purple-500 focus:outline-none"
              >
                <option value="">-- Choose Project --</option>
                {projects.map(p => (
                  <option key={p.id} value={p.id}>{p.name} ({p.client_name})</option>
                ))}
              </select>
            </div>
            <button
              onClick={handleRunMatching}
              disabled={!selectedProjectId || matchingLoading}
              className="rounded-lg bg-purple-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-purple-500 transition disabled:opacity-50 h-[42px]"
            >
              {matchingLoading ? 'Comparing Embeddings...' : 'Calculate AI Matches'}
            </button>
          </div>

          {/* Recommendations list */}
          <div className="space-y-4">
            {recommendations.length > 0 ? (
              recommendations.map((rec) => (
                <div key={rec.employee_id} className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md grid gap-6 md:grid-cols-4">
                  {/* Score */}
                  <div className="flex flex-col items-center justify-center border-b md:border-b-0 md:border-r border-slate-800 pb-4 md:pb-0 md:pr-6">
                    <div className="relative flex items-center justify-center">
                      {/* Circle Score */}
                      <div className="h-20 w-20 rounded-full border-4 border-purple-500/20 flex items-center justify-center text-xl font-extrabold text-white">
                        {rec.match_score}%
                      </div>
                    </div>
                    <span className="text-xs font-semibold text-lime-400 mt-3">Confidence Score</span>
                    <span className="text-[10px] text-slate-500 mt-1">Semantic: {rec.semantic_score}% • Skills: {rec.skills_score}%</span>
                  </div>

                  {/* Profile info */}
                  <div className="md:col-span-2 space-y-4">
                    <div>
                      <h4 className="text-xl font-bold text-white">{rec.first_name} {rec.last_name}</h4>
                      <p className="text-xs text-slate-400 mt-0.5">{rec.email} • {rec.experience_years} years experience</p>
                    </div>

                    <div className="space-y-1.5">
                      <h5 className="text-xs font-bold uppercase text-slate-500">AI Logic Matching Rationale</h5>
                      <ul className="text-xs text-slate-300 list-disc list-inside space-y-1">
                        {rec.reasons.map((r: string, idx: number) => (
                          <li key={idx}>{r}</li>
                        ))}
                      </ul>
                    </div>

                    {/* Skill Gaps */}
                    {rec.gaps_detected.length > 0 && (
                      <div className="space-y-1.5">
                        <h5 className="text-xs font-bold uppercase text-red-400">Skill Gaps Detected</h5>
                        <div className="flex flex-wrap gap-2">
                          {rec.gaps_detected.map((g: any, idx: number) => (
                            <span key={idx} className="rounded bg-red-500/10 border border-red-500/20 px-2 py-0.5 text-[10px] text-red-400">
                              {g.skill}: {g.reason}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Action and recommendations */}
                  <div className="flex flex-col justify-between border-t md:border-t-0 md:border-l border-slate-800 pt-4 md:pt-0 md:pl-6">
                    {/* Courses */}
                    <div className="space-y-2">
                      <h5 className="text-xs font-bold uppercase text-emerald-400">Suggested Courses</h5>
                      <div className="space-y-1 max-h-24 overflow-y-auto pr-1">
                        {rec.recommended_courses.slice(0, 2).map((c: any, idx: number) => (
                          <div key={idx} className="text-[10px] bg-slate-950 p-1.5 rounded border border-slate-800">
                            <span className="font-semibold text-slate-300 block truncate">{c.course_name}</span>
                            <span className="text-slate-500">{c.provider} • Gap: {c.skill}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    <button
                      onClick={() => handleQuickAllocate(rec.employee_id, parseInt(selectedProjectId))}
                      className={`w-full rounded-lg py-2 text-xs font-semibold text-white transition mt-4 ${
                        rec.availability_status === 'Fully Allocated' 
                          ? 'bg-slate-800 hover:bg-slate-700' 
                          : 'bg-emerald-600 hover:bg-emerald-500'
                      }`}
                    >
                      {rec.availability_status === 'Fully Allocated' ? 'Request Concurrency' : 'Allocate Candidate'}
                    </button>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center text-slate-500 text-sm py-16">
                Choose a project and click "Calculate AI Matches" to trigger the semantic and profile ranking engine.
              </div>
            )}
          </div>
        </div>
      )}

      {/* Tab: Search */}
      {activeTab === 'search' && (
        <div className="space-y-6">
          <form onSubmit={handleSearchSubmit} className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md flex gap-3">
            <input
              type="text"
              required
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="e.g. Find Python developers with Docker and AWS experience available within 30 days"
              className="flex-1 rounded-lg border border-slate-800 bg-slate-950 px-4 py-2.5 text-sm text-white placeholder-slate-600 focus:border-purple-500 focus:outline-none"
            />
            <button
              type="submit"
              disabled={searchLoading}
              className="rounded-lg bg-purple-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-purple-500 transition disabled:opacity-50"
            >
              {searchLoading ? 'Searching Embeddings...' : 'Search'}
            </button>
          </form>

          {/* Search results */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {searchResults.length > 0 ? (
              searchResults.map((emp) => (
                <div key={emp.employee_id} className="rounded-xl border border-slate-800 bg-slate-900/40 p-5 backdrop-blur-md flex flex-col justify-between h-[220px]">
                  <div>
                    <div className="flex justify-between items-start">
                      <h4 className="font-bold text-white text-base">{emp.first_name} {emp.last_name}</h4>
                      <span className="rounded bg-lime-400/10 border border-purple-500/20 px-2 py-0.5 text-[10px] font-bold text-lime-400">
                        Score: {emp.search_score}%
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">{emp.email} • {emp.experience_years}y exp</p>
                    
                    {/* Matching skills in search query */}
                    {emp.matched_skills_in_query.length > 0 && (
                      <div className="flex gap-1.5 flex-wrap mt-3">
                        {emp.matched_skills_in_query.map((s: string) => (
                          <span key={s} className="rounded bg-emerald-500/10 border border-emerald-500/20 px-1.5 py-0.5 text-[9px] font-bold text-emerald-400">
                            {s}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="border-t border-slate-800/80 pt-3 flex justify-between items-center text-xs">
                    <span className={`font-semibold ${
                      emp.availability_status === 'Available' ? 'text-emerald-400' :
                      emp.availability_status === 'Partially Allocated' ? 'text-amber-400' : 'text-rose-400'
                    }`}>
                      {emp.availability_status}
                    </span>
                    <span className="text-slate-500">Supply Code: EMP-{emp.employee_id}</span>
                  </div>
                </div>
              ))
            ) : (
              <div className="col-span-3 text-center text-slate-500 text-sm py-16">
                {searchLoading ? 'Scanning candidate vectors...' : 'Input a natural language search query to locate talent semantically.'}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
