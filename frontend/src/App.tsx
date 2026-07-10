import React, { useState } from 'react';
import { Login } from './components/Login';
import { Dashboard } from './components/Dashboard';
import { Profile } from './components/Profile';
import { Projects } from './components/Projects';
import { Matching } from './components/Matching';
import { Reports } from './components/Reports';

import './App.css';

export const App: React.FC = () => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [role, setRole] = useState<string | null>(localStorage.getItem('role'));
  const [activeTab, setActiveTab] = useState<string>('dashboard');

  const handleLoginSuccess = (newToken: string, newRole: string) => {
    localStorage.setItem('token', newToken);
    localStorage.setItem('role', newRole);
    setToken(newToken);
    setRole(newRole);
    setActiveTab('dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    setToken(null);
    setRole(null);
  };

  // If token is invalid or not found, force Login
  if (!token || !role) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  // Sidebar item configuration
  const sidebarItems = [
    { id: 'dashboard', name: 'Analytics Dashboard', icon: (
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ), roles: ['Admin', 'Manager', 'Resource Manager', 'HR', 'Employee'] },
    
    { id: 'profile', name: 'My Profile & Inbox', icon: (
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
      </svg>
    ), roles: ['Admin', 'Manager', 'Resource Manager', 'HR', 'Employee'] },
    
    { id: 'projects', name: 'Projects Pipeline', icon: (
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
      </svg>
    ), roles: ['Admin', 'Manager', 'Resource Manager', 'HR'] },
    
    { id: 'matching', name: 'AI Allocation Engine', icon: (
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
      </svg>
    ), roles: ['Admin', 'Manager', 'Resource Manager'] },
    
    { id: 'reports', name: 'Workforce Reports', icon: (
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 17v-2m3 2v-4m3 4v-6m2 10H3a2 2 0 01-2-2V5a2 2 0 012-2h18a2 2 0 012 2v13a2 2 0 01-2 2z" />
      </svg>
    ), roles: ['Admin', 'Manager', 'Resource Manager', 'HR'] }
  ];

  const filteredItems = sidebarItems.filter(item => item.roles.includes(role));

  return (
    <div className="flex min-h-screen bg-slate-950 font-sans">
      {/* Sidebar */}
      <aside className="w-64 border-r border-slate-900 bg-slate-950 flex flex-col justify-between p-6">
        <div className="space-y-8">
          <div className="flex items-center gap-2 pb-4 border-b border-slate-900">
            <div className="h-8 w-8 rounded-lg bg-purple-600 flex items-center justify-center text-white font-extrabold text-sm shadow-md shadow-blue-500/20">
              U
            </div>
            <div>
              <span className="font-extrabold text-sm text-white tracking-wide block">TalentSphere AI</span>
              <span className="text-[10px] text-slate-500 font-bold block uppercase tracking-wider">AI workforce</span>
            </div>
          </div>

          <nav className="space-y-1.5">
            {filteredItems.map(item => (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-lg text-xs font-semibold tracking-wide transition ${
                  activeTab === item.id 
                    ? 'bg-lime-400/10 text-lime-400 border border-lime-400/20' 
                    : 'text-slate-400 hover:text-slate-200 border border-transparent'
                }`}
              >
                {item.icon}
                <span>{item.name}</span>
              </button>
            ))}
          </nav>
        </div>

        {/* User profile logout summary */}
        <div className="border-t border-slate-900 pt-6 space-y-4">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-full bg-slate-800 flex items-center justify-center text-slate-300 font-bold text-xs">
              U
            </div>
            <div className="truncate">
              <span className="text-xs font-bold text-white block">Active Account</span>
              <span className="text-[10px] text-slate-500 block truncate">{role}</span>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 rounded-lg border border-slate-900 bg-slate-950 py-2 text-xs font-semibold text-rose-500 hover:bg-rose-500/5 hover:border-rose-500/20 transition"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
            </svg>
            <span>Log Out</span>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 bg-slate-950 p-10 overflow-y-auto h-screen">
        {activeTab === 'dashboard' && <Dashboard token={token} />}
        {activeTab === 'profile' && <Profile token={token} />}
        {activeTab === 'projects' && <Projects token={token} />}
        {activeTab === 'matching' && <Matching token={token} />}
        {activeTab === 'reports' && <Reports token={token} />}
      </main>
    </div>
  );
};

export default App;
