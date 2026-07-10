import React, { useEffect, useState } from 'react';

interface ProjectsProps {
  token: string;
}

export const Projects: React.FC<ProjectsProps> = ({ token }) => {
  const [projects, setProjects] = useState<any[]>([]);
  const [employees, setEmployees] = useState<any[]>([]);
  const [managers, setManagers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Selected project state
  const [selectedProject, setSelectedProject] = useState<any>(null);

  // Form states for Create Project
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [name, setName] = useState('');
  const [clientName, setClientName] = useState('');
  const [budget, setBudget] = useState('100000');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [priority, setPriority] = useState('Medium');
  const status = 'Proposed';
  const [teamSize, setTeamSize] = useState('3');
  const [description, setDescription] = useState('');
  const [selectedManagerId, setSelectedManagerId] = useState('');

  // Form states for Assignment Allocation
  const [assignEmployeeId, setAssignEmployeeId] = useState('');
  const [assignRole, setAssignRole] = useState('');
  const [assignAlloc, setAssignAlloc] = useState('100');

  const headers = { 'Authorization': `Bearer ${token}` };

  const loadData = async () => {
    setLoading(true);
    try {
      const [projRes, empRes, mgrRes] = await Promise.all([
        fetch('http://127.0.0.1:8000/api/v1/projects/', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/employees/?role=Employee', { headers }),
        fetch('http://127.0.0.1:8000/api/v1/employees/?role=Manager', { headers })
      ]);

      if (projRes.ok) setProjects(await projRes.ok ? await projRes.json() : []);
      if (empRes.ok) setEmployees(await empRes.json());
      if (mgrRes.ok) setManagers(await mgrRes.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [token]);

  const handleCreateProjectSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Find the manager profile ID for the selected employee ID
    // Since selectedManagerId is employee_id, let's find or set it.
    // Wait, manager_id in projects refers to managers.id in database.
    // So we need to fetch manager profile from backend. Let's make sure the backend handles manager assignment.
    // Let's pass the employee's manager profile if we can, or just set it to null/default.
    // In seed script, manager profile mapping was verified. Let's look up manager profiles.
    // To make it simple, we can fetch projects details to see manager profiles or just submit the selected manager id.
    // Wait, in db managers table has its own auto-increment PK ID. We can make a request to map manager employee id to manager id,
    // or since manager profile uselist=False, we can fetch managers profile endpoint. To keep it clean, let's just pass null or the manager profile ID.
    // Let's check: we can fetch manager profile ID by calling the employee details.
    let managerProfileId: number | null = null;
    if (selectedManagerId) {
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/v1/employees/${selectedManagerId}`, { headers });
        if (res.ok) {
          const empData = await res.json();
          managerProfileId = empData.manager_profile?.id || null;
        }
      } catch (err) {
        console.error(err);
      }
    }

    try {
      const res = await fetch('http://127.0.0.1:8000/api/v1/projects/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          name,
          client_name: clientName,
          budget: parseFloat(budget),
          start_date: startDate,
          end_date: endDate,
          priority,
          status,
          team_size_target: parseInt(teamSize),
          description,
          manager_id: managerProfileId
        })
      });

      if (res.ok) {
        setName('');
        setClientName('');
        setDescription('');
        setShowCreateForm(false);
        loadData();
      } else {
        const err = await res.json();
        alert(`Error creating project: ${err.detail || 'Validation failed'}`);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleAssignmentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProject || !assignEmployeeId) return;

    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/projects/${selectedProject.id}/assignments`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          project_id: selectedProject.id,
          employee_id: parseInt(assignEmployeeId),
          assigned_role: assignRole,
          start_date: selectedProject.start_date,
          end_date: selectedProject.end_date,
          allocation_percentage: parseInt(assignAlloc),
          status: 'Approved' // auto-approve assignments
        })
      });

      if (res.ok) {
        setAssignEmployeeId('');
        setAssignRole('');
        // Refresh project details
        const detailsRes = await fetch(`http://127.0.0.1:8000/api/v1/projects/${selectedProject.id}`, { headers });
        if (detailsRes.ok) {
          const updatedProj = await detailsRes.json();
          setSelectedProject(updatedProj);
        }
        loadData();
      } else {
        const err = await res.json();
        alert(`Failed to allocate resource: ${err.detail}`);
      }
    } catch (err) {
      console.error(err);
    }
  };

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

  return (
    <div className="space-y-8 text-slate-100">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight text-white">Client Project Management</h2>
          <p className="text-slate-400">Establish corporate projects, set skill requirements, and allocate technical teams.</p>
        </div>
        <button
          onClick={() => setShowCreateForm(!showCreateForm)}
          className="rounded-lg bg-purple-600 px-4 py-2 text-sm font-semibold text-white hover:bg-purple-500 transition"
        >
          {showCreateForm ? 'Cancel' : 'Create Project'}
        </button>
      </div>

      {/* Create Project Form */}
      {showCreateForm && (
        <form onSubmit={handleCreateProjectSubmit} className="rounded-xl border border-slate-800 bg-slate-900/60 p-6 cyber-card backdrop-blur-md grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Project Name</label>
            <input
              type="text" required value={name} onChange={(e) => setName(e.target.value)}
              placeholder="e.g. AWS Migration Platform"
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>
          
          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Client Name</label>
            <input
              type="text" required value={clientName} onChange={(e) => setClientName(e.target.value)}
              placeholder="e.g. Healthcare Inc"
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Budget ($)</label>
            <input
              type="number" required value={budget} onChange={(e) => setBudget(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Target Team Size</label>
            <input
              type="number" required value={teamSize} onChange={(e) => setTeamSize(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Select Project Director (Manager)</label>
            <select
              value={selectedManagerId} onChange={(e) => setSelectedManagerId(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            >
              <option value="">-- Choose Manager --</option>
              {managers.map(m => (
                <option key={m.id} value={m.id}>{m.first_name} {m.last_name}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Start Date</label>
            <input
              type="date" required value={startDate} onChange={(e) => setStartDate(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">End Date</label>
            <input
              type="date" required value={endDate} onChange={(e) => setEndDate(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Priority</label>
            <select
              value={priority} onChange={(e) => setPriority(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            >
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
              <option value="Critical">Critical</option>
            </select>
          </div>

          <div className="sm:col-span-3">
            <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">Description</label>
            <textarea
              rows={3} value={description} onChange={(e) => setDescription(e.target.value)}
              placeholder="Detail project deliverables, architectures, and expectations..."
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-white focus:border-purple-500 focus:outline-none"
            />
          </div>

          <div className="sm:col-span-3 text-right">
            <button
              type="submit"
              className="rounded-lg bg-emerald-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-emerald-500 transition"
            >
              Save Project Record
            </button>
          </div>
        </form>
      )}

      {/* Projects List & Details */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* List */}
        <div className="lg:col-span-1 rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md h-[550px] overflow-y-auto space-y-4">
          <h3 className="text-lg font-bold text-white border-b border-slate-800 pb-3">Active Pipeline</h3>
          {projects.map((proj) => (
            <div
              key={proj.id}
              onClick={() => setSelectedProject(proj)}
              className={`cursor-pointer rounded-lg border p-4 transition ${
                selectedProject?.id === proj.id 
                  ? 'border-purple-500 bg-purple-500/5' 
                  : 'border-slate-800 hover:border-slate-700 bg-slate-950/20'
              }`}
            >
              <div className="flex justify-between items-start">
                <h4 className="font-bold text-white text-sm truncate max-w-[150px]">{proj.name}</h4>
                <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                  proj.priority === 'Critical' ? 'bg-red-500/10 text-red-400 border border-red-500/20' :
                  proj.priority === 'High' ? 'bg-orange-500/10 text-orange-400 border border-orange-500/20' :
                  'bg-slate-500/10 text-slate-400 border border-slate-500/20'
                }`}>{proj.priority}</span>
              </div>
              <p className="text-xs text-slate-400 mt-1">{proj.client_name}</p>
              <div className="flex justify-between text-[10px] text-slate-500 mt-3">
                <span>Start: {proj.start_date}</span>
                <span className={`font-semibold ${
                  proj.status === 'Active' ? 'text-emerald-400' : 'text-slate-400'
                }`}>{proj.status}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Detail Panel */}
        <div className="lg:col-span-2 rounded-xl border border-slate-800 bg-slate-900/40 p-6 cyber-card backdrop-blur-md h-[550px] overflow-y-auto">
          {selectedProject ? (
            <div className="space-y-6">
              <div className="flex justify-between items-start border-b border-slate-800 pb-4">
                <div>
                  <h3 className="text-2xl font-bold text-white">{selectedProject.name}</h3>
                  <p className="text-sm text-slate-400 mt-1">{selectedProject.client_name} • Budget: ${selectedProject.budget.toLocaleString()}</p>
                </div>
                <span className="rounded-full bg-slate-950 border border-slate-800 px-3 py-1 text-xs font-semibold text-slate-300">
                  Status: {selectedProject.status}
                </span>
              </div>

              <div className="text-sm space-y-4">
                <div>
                  <h4 className="font-semibold text-white uppercase text-xs tracking-wider text-slate-500 mb-1">Description</h4>
                  <p className="text-slate-300 bg-slate-950/30 p-3 rounded-lg border border-slate-800/40">{selectedProject.description || 'No description provided.'}</p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-semibold text-white uppercase text-xs tracking-wider text-slate-500 mb-1">Project Period</h4>
                    <p className="text-slate-300">{selectedProject.start_date} to {selectedProject.end_date}</p>
                  </div>
                  <div>
                    <h4 className="font-semibold text-white uppercase text-xs tracking-wider text-slate-500 mb-1">Assigned Director</h4>
                    <p className="text-slate-300">
                      {selectedProject.project_manager 
                        ? `${selectedProject.project_manager.employee.first_name} ${selectedProject.project_manager.employee.last_name}` 
                        : 'None Assigned'}
                    </p>
                  </div>
                </div>

                {/* Team Allocations */}
                <div>
                  <h4 className="font-semibold text-white uppercase text-xs tracking-wider text-slate-500 mb-2">Allocated Team</h4>
                  <div className="space-y-2">
                    {selectedProject.assignments?.length > 0 ? (
                      selectedProject.assignments.map((as: any) => (
                        <div key={as.id} className="rounded-lg border border-slate-800 bg-slate-950/20 px-4 py-3 flex items-center justify-between">
                          <div>
                            <span className="font-semibold text-white text-sm">{as.employee?.first_name} {as.employee?.last_name}</span>
                            <span className="text-xs text-slate-500 ml-2">({as.assigned_role})</span>
                          </div>
                          <span className="text-xs font-bold text-lime-400 bg-lime-400/10 border border-purple-500/10 rounded-full px-2 py-0.5">
                            Allocation: {as.allocation_percentage}%
                          </span>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500 py-4">No employees allocated to this project team yet.</p>
                    )}
                  </div>
                </div>

                {/* Add Assignment Form */}
                <div className="border-t border-slate-800 pt-4">
                  <h4 className="font-semibold text-white uppercase text-xs tracking-wider text-slate-500 mb-3">Allocate Resources</h4>
                  <form onSubmit={handleAssignmentSubmit} className="grid gap-3 sm:grid-cols-3">
                    <select
                      required value={assignEmployeeId} onChange={(e) => setAssignEmployeeId(e.target.value)}
                      className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none"
                    >
                      <option value="">-- Choose Employee --</option>
                      {employees.map(e => (
                        <option key={e.id} value={e.id}>{e.first_name} {e.last_name} ({e.availability_status})</option>
                      ))}
                    </select>

                    <input
                      type="text" required placeholder="Project Role, e.g. QA Lead"
                      value={assignRole} onChange={(e) => setAssignRole(e.target.value)}
                      className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none"
                    />

                    <div className="flex gap-2">
                      <select
                        value={assignAlloc} onChange={(e) => setAssignAlloc(e.target.value)}
                        className="flex-1 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white focus:outline-none"
                      >
                        <option value="25">25% Alloc</option>
                        <option value="50">50% Alloc</option>
                        <option value="75">75% Alloc</option>
                        <option value="100">100% Alloc</option>
                      </select>
                      <button
                        type="submit"
                        className="rounded-lg bg-purple-600 px-4 py-2 text-xs font-semibold text-white hover:bg-purple-500 transition"
                      >
                        Assign
                      </button>
                    </div>
                  </form>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex h-full items-center justify-center text-slate-500 text-sm">
              Select a project from the pipeline checklist to review detailed team structures and assignments.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
