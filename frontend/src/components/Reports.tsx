import React, { useEffect, useState } from 'react';

interface ReportsProps {
  token: string;
}

export const Reports: React.FC<ReportsProps> = ({ token }) => {
  const [activeReport, setActiveReport] = useState<'allocations' | 'bench' | 'skills' | 'courses'>('allocations');
  const [allocationsData, setAllocationsData] = useState<any[]>([]);
  const [benchData, setBenchData] = useState<any[]>([]);
  const [skillsMatrix, setSkillsMatrix] = useState<any[]>([]);
  const [coursesData, setCoursesData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const headers = { 'Authorization': `Bearer ${token}` };

  const loadReport = async () => {
    setLoading(true);
    try {
      if (activeReport === 'allocations') {
        const res = await fetch('http://127.0.0.1:8000/api/v1/reports/allocations', { headers });
        if (res.ok) setAllocationsData(await res.json());
      } else if (activeReport === 'bench') {
        const res = await fetch('http://127.0.0.1:8000/api/v1/reports/bench-report', { headers });
        if (res.ok) setBenchData(await res.json());
      } else if (activeReport === 'skills') {
        const res = await fetch('http://127.0.0.1:8000/api/v1/reports/skills-matrix', { headers });
        if (res.ok) setSkillsMatrix(await res.json());
      } else if (activeReport === 'courses') {
        const res = await fetch('http://127.0.0.1:8000/api/v1/reports/training-recommendations', { headers });
        if (res.ok) setCoursesData(await res.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReport();
  }, [activeReport, token]);

  // Core enterprise skills list for skills matrix columns mapping
  const skillsColumns = [
    'Python', 'FastAPI', 'Java', 'Go', 'TypeScript', 'React', 'HTML/CSS', 
    'PostgreSQL', 'Docker', 'Kubernetes', 'AWS', 'Terraform', 
    'Scikit-learn', 'Pandas', 'Sentence Transformers'
  ];

  return (
    <div className="space-y-8 text-slate-100">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white">Workforce Reporting Center</h2>
        <p className="text-slate-400">Generate structured analytical data grids for client projects, capacity audits, and skill matrices.</p>
      </div>

      {/* Select Report Menu */}
      <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-4">
        <button
          onClick={() => setActiveReport('allocations')}
          className={`rounded-lg px-4 py-2 text-xs font-semibold border transition ${
            activeReport === 'allocations' 
              ? 'bg-purple-600 border-purple-500 text-white' 
              : 'border-slate-800 bg-slate-900/40 text-slate-400 hover:text-white'
          }`}
        >
          Project Allocation Feed
        </button>
        <button
          onClick={() => setActiveReport('skills')}
          className={`rounded-lg px-4 py-2 text-xs font-semibold border transition ${
            activeReport === 'skills' 
              ? 'bg-purple-600 border-purple-500 text-white' 
              : 'border-slate-800 bg-slate-900/40 text-slate-400 hover:text-white'
          }`}
        >
          Workforce Skills Matrix
        </button>
        <button
          onClick={() => setActiveReport('bench')}
          className={`rounded-lg px-4 py-2 text-xs font-semibold border transition ${
            activeReport === 'bench' 
              ? 'bg-purple-600 border-purple-500 text-white' 
              : 'border-slate-800 bg-slate-900/40 text-slate-400 hover:text-white'
          }`}
        >
          Bench Resource Aging Audit
        </button>
        <button
          onClick={() => setActiveReport('courses')}
          className={`rounded-lg px-4 py-2 text-xs font-semibold border transition ${
            activeReport === 'courses' 
              ? 'bg-purple-600 border-purple-500 text-white' 
              : 'border-slate-800 bg-slate-900/40 text-slate-400 hover:text-white'
          }`}
        >
          L&D Course Recommendation Summary
        </button>
      </div>

      {/* Grid Container */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
        {loading ? (
          <div className="flex h-64 items-center justify-center">
            <svg className="h-8 w-8 animate-spin text-lime-400" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
          </div>
        ) : (
          <div className="overflow-x-auto">
            {/* REPORT 1: ALLOCATIONS */}
            {activeReport === 'allocations' && (
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                    <th className="pb-3">Project Target</th>
                    <th className="pb-3">Client</th>
                    <th className="pb-3">Status</th>
                    <th className="pb-3 text-right">Team Staff Size</th>
                    <th className="pb-3 text-right">Allocation Budget</th>
                    <th className="pb-3 text-right">Active Allocations</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {allocationsData.map((p) => (
                    <tr key={p.project_id} className="text-slate-300 hover:bg-slate-900/10">
                      <td className="py-4 font-bold text-white text-sm">{p.project_name}</td>
                      <td className="py-4 text-slate-400">{p.client_name}</td>
                      <td className="py-4">
                        <span className={`rounded-full px-2 py-0.5 font-semibold text-[10px] ${
                          p.status === 'Active' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-slate-500/10 text-slate-400'
                        }`}>{p.status}</span>
                      </td>
                      <td className="py-4 text-right font-medium">{p.assignments.length} allocated</td>
                      <td className="py-4 text-right">${p.budget.toLocaleString()}</td>
                      <td className="py-4 text-right">
                        <div className="text-left max-w-[200px] inline-block space-y-1">
                          {p.assignments.map((as: any) => (
                            <div key={as.assignment_id} className="text-[10px] bg-slate-950 p-1 rounded border border-slate-800 flex justify-between gap-4">
                              <span>{as.first_name} {as.last_name}</span>
                              <span className="font-bold text-lime-400">{as.allocation_percentage}%</span>
                            </div>
                          ))}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {/* REPORT 2: SKILLS MATRIX */}
            {activeReport === 'skills' && (
              <div className="max-h-[500px] overflow-y-auto">
                <table className="w-full text-left border-collapse text-[10px]">
                  <thead className="sticky top-0 bg-slate-900 z-10">
                    <tr className="border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                      <th className="pb-3 pr-4 bg-slate-900">Resource Name</th>
                      <th className="pb-3 bg-slate-900">Cost Center</th>
                      {skillsColumns.map((col) => (
                        <th key={col} className="pb-3 text-center px-2 bg-slate-900 font-medium truncate max-w-[80px]">{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/50">
                    {skillsMatrix.map((row) => (
                      <tr key={row.employee_id} className="text-slate-300 hover:bg-slate-900/15">
                        <td className="py-3 font-bold text-white text-xs pr-4">{row.employee_name}</td>
                        <td className="py-3 text-slate-500">{row.department}</td>
                        {skillsColumns.map((col) => {
                          const level = row.skills[col] || 'N/A';
                          return (
                            <td key={col} className="py-3 text-center px-1">
                              <span className={`inline-block w-full py-0.5 rounded text-[9px] font-bold ${
                                level === 'Master' ? 'bg-purple-500/10 text-purple-400' :
                                level === 'Expert' ? 'bg-purple-500/10 text-lime-400' :
                                level === 'Intermediate' ? 'bg-emerald-500/10 text-emerald-400' :
                                level === 'Beginner' ? 'bg-slate-500/10 text-slate-400' : 'text-slate-700'
                              }`}>
                                {level === 'N/A' ? '-' : level}
                              </span>
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* REPORT 3: BENCH AGING */}
            {activeReport === 'bench' && (
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                    <th className="pb-3">Resource Name</th>
                    <th className="pb-3">Department</th>
                    <th className="pb-3 text-right">Years Experience</th>
                    <th className="pb-3 text-right">Idle Aging duration</th>
                    <th className="pb-3 pr-4">Profile Skillsets</th>
                    <th className="pb-3 text-right">Bench Date Start</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {benchData.map((emp) => (
                    <tr key={emp.employee_id} className="text-slate-300 hover:bg-slate-900/10">
                      <td className="py-4 font-bold text-white text-sm">{emp.employee_name}</td>
                      <td className="py-4 text-slate-400">{emp.department}</td>
                      <td className="py-4 text-right">{emp.experience_years} years</td>
                      <td className="py-4 text-right font-medium">
                        <span className={`rounded-full px-2 py-0.5 font-bold ${
                          emp.days_on_bench >= 15 ? 'bg-red-500/15 text-red-400' : 'bg-slate-500/10 text-slate-400'
                        }`}>
                          {emp.days_on_bench} days on bench
                        </span>
                      </td>
                      <td className="py-4 text-xs pr-4 text-slate-400 italic max-w-[250px] truncate">{emp.skills}</td>
                      <td className="py-4 text-right text-slate-500">{emp.bench_start_date || 'N/A'}</td>
                    </tr>
                  ))}
                  {benchData.length === 0 && (
                    <tr>
                      <td colSpan={6} className="py-8 text-center text-slate-500">Zero overhead. Complete billing utilization!</td>
                    </tr>
                  )}
                </tbody>
              </table>
            )}

            {/* REPORT 4: L&D RECOMMENDATIONS */}
            {activeReport === 'courses' && (
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                    <th className="pb-3">Target Employee</th>
                    <th className="pb-3">Department</th>
                    <th className="pb-3">Deficit Gap Skill</th>
                    <th className="pb-3">Assigned Course</th>
                    <th className="pb-3">Suggested Provider</th>
                    <th className="pb-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {coursesData.map((rec) => (
                    <tr key={rec.recommendation_id} className="text-slate-300 hover:bg-slate-900/10">
                      <td className="py-4 font-bold text-white text-sm">{rec.employee_name}</td>
                      <td className="py-4 text-slate-400">{rec.department}</td>
                      <td className="py-4">
                        <span className="rounded bg-red-500/5 px-2 py-0.5 border border-red-500/10 text-red-400 font-medium">
                          {rec.skill_needed}
                        </span>
                      </td>
                      <td className="py-4 font-medium text-slate-200">{rec.course_name}</td>
                      <td className="py-4 text-slate-400">{rec.suggested_provider}</td>
                      <td className="py-4">
                        <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          rec.status === 'Completed' ? 'bg-emerald-500/10 text-emerald-400' :
                          rec.status === 'In Progress' ? 'bg-amber-500/10 text-amber-400' : 'bg-slate-500/10 text-slate-400'
                        }`}>{rec.status}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
