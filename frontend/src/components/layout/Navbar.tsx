import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { LogOut, Activity } from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const getInitials = (name?: string) => {
    if (!name) return 'U';
    const parts = name.trim().split(' ');
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  };

  return (
    <header className="h-16 bg-white/90 dark:bg-slate-900/90 border-b border-slate-200 dark:border-slate-800 backdrop-blur-md px-4 sm:px-6 flex items-center justify-between sticky top-0 z-40 transition-colors duration-200 shadow-sm dark:shadow-none">
      {/* Left side: Application Name / Logo & Workspace status indicator */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-600 to-indigo-600 flex items-center justify-center text-white shadow-md shadow-sky-500/20">
            <Activity className="w-4 h-4" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-extrabold tracking-tight font-mono text-slate-900 dark:text-white leading-tight">
              CAFE-MH
            </span>
            <span className="text-[10px] text-slate-500 dark:text-slate-400 font-medium hidden md:inline leading-tight">
              Causal AI Policy Framework
            </span>
          </div>
        </div>

        <div className="hidden lg:flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400 pl-3 border-l border-slate-200 dark:border-slate-800">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span className="font-mono text-slate-600 dark:text-slate-300 text-[11px]">Maharashtra Flood Governance</span>
        </div>
      </div>

      {/* Right side: Theme Toggle, Logged-in User Profile & Logout Option */}
      <div className="flex items-center gap-3 sm:gap-4">
        {/* Global Theme Toggle */}
        <ThemeToggle />

        <div className="h-5 w-px bg-slate-200 dark:bg-slate-800"></div>

        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-sky-600 to-indigo-600 flex items-center justify-center text-white text-xs font-bold font-mono shadow-md shadow-sky-600/20 shrink-0">
            {getInitials(user?.full_name)}
          </div>
          <div className="hidden sm:flex flex-col text-left">
            <span className="text-xs font-semibold text-slate-800 dark:text-slate-100 leading-tight">
              {user?.full_name || 'Logged In User'}
            </span>
            <span className="text-[11px] text-slate-500 dark:text-slate-400 font-mono leading-tight">
              {user?.email || 'user@cafe-mh.gov.in'}
            </span>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-rose-100 hover:text-rose-700 text-slate-700 border border-slate-200 hover:border-rose-300 dark:bg-slate-800 dark:hover:bg-rose-950/70 dark:hover:text-rose-300 dark:text-slate-300 dark:border-slate-700 dark:hover:border-rose-800/80 text-xs font-semibold transition-all cursor-pointer shadow-sm active:scale-95"
          title="Sign out of research portal"
          aria-label="Logout"
        >
          <LogOut className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Logout</span>
        </button>
      </div>
    </header>
  );
};
