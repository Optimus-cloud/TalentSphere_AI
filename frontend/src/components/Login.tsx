import React, { useState } from 'react';

interface LoginProps {
  onLoginSuccess: (token: string, role: string) => void;
}

export const Login: React.FC<LoginProps> = ({ onLoginSuccess }) => {
  const [isSignUp, setIsSignUp] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [selectedRole, setSelectedRole] = useState('Employee');
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    setLoading(true);

    try {
      if (isSignUp) {
        // Sign Up Flow
        const regResponse = await fetch('http://127.0.0.1:8000/api/v1/auth/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            email,
            password,
            first_name: firstName,
            last_name: lastName,
            role: selectedRole
          }),
        });

        if (!regResponse.ok) {
          const errData = await regResponse.json();
          throw new Error(errData.detail || 'Registration failed. Try again.');
        }

        // Auto Log-in after successful registration
        const logResponse = await fetch('http://127.0.0.1:8000/api/v1/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, password }),
        });

        if (!logResponse.ok) {
          throw new Error('Registration succeeded, but auto-login failed. Please sign in manually.');
        }

        const logData = await logResponse.json();
        onLoginSuccess(logData.access_token, logData.role);
      } else {
        // Sign In Flow
        const response = await fetch('http://127.0.0.1:8000/api/v1/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, password }),
        });

        if (!response.ok) {
          const errData = await response.json();
          throw new Error(errData.detail || 'Login failed. Please check credentials.');
        }

        const data = await response.json();
        onLoginSuccess(data.access_token, data.role);
      }
    } catch (err: any) {
      setError(err.message || 'Server connection error. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleToggleMode = () => {
    setIsSignUp(!isSignUp);
    setError('');
    setSuccessMsg('');
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 px-4 py-12 relative overflow-hidden">
      {/* Animated Floating Gradient Blobs (Vibrant neon glow) */}
      <div className="absolute -top-40 -left-40 h-[500px] w-[500px] rounded-full bg-purple-600/25 blur-3xl animate-blob"></div>
      <div className="absolute -bottom-40 -right-40 h-[500px] w-[500px] rounded-full bg-lime-500/25 blur-3xl animate-blob animation-delay-2000"></div>
      <div className="absolute top-1/4 left-1/3 h-[400px] w-[400px] rounded-full bg-fuchsia-500/15 blur-3xl animate-blob animation-delay-4000"></div>
      
      <div className="relative z-10 w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/60 p-8 shadow-2xl backdrop-blur-xl">
        <div className="mb-6 text-center">
          <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-lime-500/10 text-lime-400 mb-3 border border-lime-500/20 relative overflow-hidden">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              {/* Outer rotating dashed sphere representing global talent grid */}
              <circle cx="12" cy="12" r="9" strokeWidth="1.5" stroke="currentColor" strokeDasharray="3 3" className="animate-spin" style={{ transformOrigin: 'center', animationDuration: '15s' }} />
              {/* Inner sphere outline */}
              <circle cx="12" cy="12" r="5.5" strokeWidth="1.5" stroke="currentColor" />
              {/* Core AI hub point */}
              <circle cx="12" cy="12" r="2.5" fill="currentColor" />
              {/* Orbital lattice lines */}
              <path d="M12 2.5a9.5 9.5 0 0 1 3 9.5 9.5 0 0 1-3 9.5M12 2.5a9.5 9.5 0 0 0-3 9.5 9.5 0 0 0 3 9.5" strokeWidth="0.75" stroke="currentColor" opacity="0.6" />
              <path d="M2.5 12a9.5 9.5 0 0 1 9.5-3 9.5 9.5 0 0 1 9.5 3M2.5 12a9.5 9.5 0 0 0 9.5 3 9.5 0 0 0 9.5-3" strokeWidth="0.75" stroke="currentColor" opacity="0.6" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-white">TalentSphere AI</h1>
          <p className="text-sm text-slate-400 mt-1">Enterprise Intelligence Platform</p>
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-400">
            {error}
          </div>
        )}

        {successMsg && (
          <div className="mb-4 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-400">
            {successMsg}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {isSignUp && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                  First Name
                </label>
                <input
                  type="text"
                  required
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  placeholder="John"
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white placeholder-slate-700 focus:border-purple-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                  Last Name
                </label>
                <input
                  type="text"
                  required
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  placeholder="Doe"
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-white placeholder-slate-700 focus:border-purple-500 focus:outline-none"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
              Corporate Email
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="e.g., yourname@talentsphere.ai"
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2.5 text-xs text-white placeholder-slate-700 focus:border-purple-500 focus:outline-none"
            />
          </div>

          {isSignUp && (
            <div>
              <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                Corporate Role
              </label>
              <select
                value={selectedRole}
                onChange={(e) => setSelectedRole(e.target.value)}
                className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2.5 text-xs text-white focus:border-purple-500 focus:outline-none"
              >
                <option value="Employee">Employee (Developer / Analyst)</option>
                <option value="Manager">Manager (Project Lead)</option>
                <option value="Resource Manager">Resource Manager (Allocations)</option>
                <option value="HR">HR / L&D Department</option>
                <option value="Admin">System Administrator</option>
              </select>
            </div>
          )}

          <div>
            <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
              Password
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2.5 text-xs text-white placeholder-slate-700 focus:border-purple-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center rounded-lg bg-purple-600 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-purple-500 focus:outline-none disabled:opacity-50"
          >
            {loading ? (
              <svg className="h-4 w-4 animate-spin text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
            ) : (
              isSignUp ? 'Create Corporate Account' : 'Sign In'
            )}
          </button>
        </form>

        <div className="mt-6 text-center text-xs">
          <button
            onClick={handleToggleMode}
            className="text-lime-400 font-semibold hover:text-blue-300 transition focus:outline-none"
          >
            {isSignUp 
              ? 'Already have a TalentSphere AI account? Sign In' 
              : "Don't have a login? Sign Up / Register"}
          </button>
        </div>

        <div className="mt-8 border-t border-slate-800 pt-6 text-center text-[10px] text-slate-500">
          <p>Access restricted to authorized TalentSphere AI personnel.</p>
          {!isSignUp && (
            <p className="mt-1">Quick Test Demo: <code className="text-slate-400">admin@talentsphere.ai</code> / <code className="text-slate-400">Password@123</code></p>
          )}
        </div>
      </div>
    </div>
  );
};
