import React, { useEffect, useState } from 'react';
import { 
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  LineChart, Line, PieChart, Pie, Cell 
} from 'recharts';

interface DashboardProps {
  token: string;
}

export const Dashboard: React.FC<DashboardProps> = ({ token }) => {
  const [summary, setSummary] = useState<any>(null);
  const [bench, setBench] = useState<any[]>([]);
  const [depts, setDepts] = useState<any[]>([]);
  const [gaps, setGaps] = useState<any>(null);
  const [forecast, setForecast] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const fetchDashboardData = async () => {
    setLoading(true);
    const headers = { 'Authorization': `Bearer ${token}` };

    try {
      const [sumRes, benchRes, deptRes, gapsRes, foreRes] = await Promise.all([
        fetch('http://127.0.0.1:8000/api/v1/dashboard/summary', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/dashboard/bench', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/dashboard/departments-utilization', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/dashboard/hiring-needs', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/dashboard/predictions', { headers }),
      ]);

      if (sumRes.ok) setSummary(await sumRes.json());
      if (benchRes.ok) setBench(await benchRes.json());
      if (deptRes.ok) setDepts(await deptRes.json());
      if (gapsRes.ok) setGaps(await gapsRes.json());
      if (foreRes.ok) setForecast(await foreRes.json());
    } catch (err) {
      console.error("Error loading dashboard metrics:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, [token]);

  if (loading) {
    return (
      <div className="flex h-96 items-center justify-center">
        <svg className="h-10 w-10 animate-spin text-lime-400" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      </div>
    );
  }

  // Prepping Pie Chart
  const pieData = summary ? Object.entries(summary.status_counts).map(([name, value]) => ({
    name, value
  })) : [];
  
  const COLORS = ['#22c55e', '#f59e0b', '#3b82f6', '#ef4444'];

  // Prepping Line Chart
  const lineData = forecast ? [
    { name: 'Current', bench: forecast.current_bench },
    { name: '30 Days', bench: forecast.predicted_30_days },
    { name: '60 Days', bench: forecast.predicted_60_days },
    { name: '90 Days', bench: forecast.predicted_90_days },
  ] : [];

  return (
    <div className="space-y-8 text-slate-100">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white">Resource Intelligence Dashboard</h2>
        <p className="text-slate-400">Real-time indicators of workforce capacity, allocations, and talent predictions.</p>
      </div>

      {/* KPI Cards */}
      {summary && (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
            <p className="text-sm font-semibold uppercase tracking-wider text-slate-400">Total Workforce</p>
            <h3 className="mt-2 text-4xl font-extrabold text-white">{summary.total_employees}</h3>
            <p className="mt-2 text-xs text-slate-500">Active billable employees</p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
            <p className="text-sm font-semibold uppercase tracking-wider text-slate-400">Workforce Utilization</p>
            <div className="mt-2 flex items-baseline gap-2">
              <h3 className="text-4xl font-extrabold text-white">{summary.utilization_rate}%</h3>
              <span className="text-xs text-emerald-400">Target 80%</span>
            </div>
            {/* Progress bar */}
            <div className="mt-3 h-1.5 w-full rounded-full bg-slate-800 overflow-hidden">
              <div 
                className="h-full bg-purple-500 rounded-full" 
                style={{ width: `${summary.utilization_rate}%` }}
              ></div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
            <p className="text-sm font-semibold uppercase tracking-wider text-slate-400">Bench Strength</p>
            <div className="mt-2 flex items-baseline gap-2">
              <h3 className="text-4xl font-extrabold text-white">{summary.bench_count}</h3>
              <span className="text-sm text-slate-400">({summary.bench_ratio}%)</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">Unallocated talent waiting for projects</p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
            <p className="text-sm font-semibold uppercase tracking-wider text-slate-400">Active Client Projects</p>
            <h3 className="mt-2 text-4xl font-extrabold text-white">{summary.active_projects_count}</h3>
            <p className="mt-2 text-xs text-slate-500">Projects in active status</p>
          </div>
        </div>
      )}

      {/* Grid Charts */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Department Utilization Bar Chart */}
        <div className="lg:col-span-2 rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
          <h4 className="text-lg font-bold text-white mb-4">Department Utilization Comparison</h4>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={depts} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="department_code" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} unit="%" />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }}
                  itemStyle={{ color: '#60a5fa' }}
                />
                <Legend />
                <Bar name="Utilization Rate" dataKey="utilization_rate" fill="#a3e635" radius={[4, 4, 0, 0]} />
                <Bar name="Staff Count" dataKey="headcount" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Status Distribution Pie Chart */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md flex flex-col justify-between">
          <h4 className="text-lg font-bold text-white mb-2">Workforce Availability</h4>
          <div className="h-56 relative flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={85}
                  paddingAngle={3}
                  dataKey="value"
                >
                  {pieData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
            {pieData.map((d, index) => (
              <div key={d.name} className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: COLORS[index] }}></span>
                <span>{d.name}: {d.value as any}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Grid Bench Aging and Predictions */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Bench Forecasting */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
          <h4 className="text-lg font-bold text-white mb-2">Bench Aging & Forecast Predictions</h4>
          <p className="text-xs text-slate-400 mb-6">Workforce release forecast based on project completion timelines.</p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={lineData} margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
                <Line type="monotone" name="Bench Capacity" dataKey="bench" stroke="#ec4899" strokeWidth={2.5} activeDot={{ r: 8 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Skill Gap Demand Deficits */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
          <h4 className="text-lg font-bold text-white mb-2">Supply vs. Demand Gaps</h4>
          <p className="text-xs text-slate-400 mb-4">Required skills in pipeline projects that are undersupplied in headcount.</p>
          
          <div className="space-y-4 overflow-y-auto max-h-64 pr-2">
            {gaps?.hiring_needs?.length > 0 ? (
              gaps.hiring_needs.map((item: any) => (
                <div key={item.skill} className="rounded-lg border border-slate-800/80 bg-slate-950/40 p-3.5 flex items-center justify-between">
                  <div>
                    <h5 className="font-semibold text-white text-sm">{item.skill}</h5>
                    <div className="flex gap-2 text-xs text-slate-500 mt-1">
                      <span>Project Demand: {item.project_demand}</span>
                      <span>•</span>
                      <span>Supply: {item.available_resources}</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-semibold ${
                      item.urgency === 'Critical' ? 'bg-red-500/10 text-red-400 border border-red-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                    }`}>
                      Deficit: -{item.deficit}
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-500 text-center py-12">No current skill deficits in active project pipelines.</p>
            )}
          </div>
        </div>
      </div>
      
      {/* Bench Resources Breakdown */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md">
        <h4 className="text-lg font-bold text-white mb-4">Bench Personnel Status</h4>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-semibold">
                <th className="pb-3">Employee Name</th>
                <th className="pb-3">Department</th>
                <th className="pb-3">Overall Exp</th>
                <th className="pb-3">Top Skills</th>
                <th className="pb-3 text-right">Bench Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {bench.length > 0 ? (
                bench.map((emp) => (
                  <tr key={emp.employee_id} className="text-slate-300 hover:bg-slate-900/30">
                    <td className="py-3.5 font-medium text-white">{emp.first_name} {emp.last_name}</td>
                    <td className="py-3.5 text-slate-400">{emp.department_name}</td>
                    <td className="py-3.5">{emp.experience_years} years</td>
                    <td className="py-3.5 flex gap-1.5 flex-wrap">
                      {emp.skills.map((s: string) => (
                        <span key={s} className="rounded-full bg-lime-400/10 border border-purple-500/15 px-2 py-0.5 text-xs text-lime-400">{s}</span>
                      ))}
                    </td>
                    <td className="py-3.5 text-right text-slate-500">{emp.bench_date || 'Today'}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-slate-500">Workforce is 100% allocated. Zero bench overhead!</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
