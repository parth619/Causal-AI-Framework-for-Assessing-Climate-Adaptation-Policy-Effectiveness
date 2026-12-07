import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  Home, Database, FolderKanban, ShieldAlert, Map, MapPin, Landmark, Lightbulb,
  Sliders, Award, GitBranch, Layers, Binary, ShieldCheck, HelpCircle, FileText,
  Settings, FlaskConical, ChevronDown, ChevronRight, Menu, X
} from 'lucide-react';
import { useResearch } from '../../context/ResearchContext';

interface NavItem {
  path: string;
  label: string;
  icon: React.ElementType;
}

interface NavSection {
  title: string;
  items: NavItem[];
}

const SECTIONS: NavSection[] = [
  {
    title: 'OVERVIEW',
    items: [
      { path: '/', label: 'Dashboard', icon: Home },
    ],
  },
  {
    title: 'DATA MANAGEMENT',
    items: [
      { path: '/data', label: 'Data Sources', icon: Database },
      { path: '/datasets', label: 'Dataset Manager', icon: FolderKanban },
      { path: '/data-quality', label: 'Data Quality', icon: ShieldAlert },
    ],
  },
  {
    title: 'GEOSPATIAL INTELLIGENCE',
    items: [
      { path: '/map', label: 'Maharashtra Map', icon: Map },
      { path: '/districts', label: 'District Explorer', icon: MapPin },
    ],
  },
  {
    title: 'POLICY INTELLIGENCE',
    items: [
      { path: '/policies', label: 'Policy Registry', icon: Landmark },
      { path: '/recommendations', label: 'Policy Recommendations', icon: Lightbulb },
    ],
  },
  {
    title: 'CAUSAL RESEARCH',
    items: [
      { path: '/analysis', label: 'Analysis Configuration', icon: Sliders },
      { path: '/results', label: 'Treatment Effects', icon: Award },
      { path: '/heterogeneity', label: 'Heterogeneous Effects', icon: Layers },
      { path: '/dag', label: 'DAG Builder', icon: GitBranch },
      { path: '/counterfactual', label: 'Counterfactual Analysis', icon: Binary },
      { path: '/robustness', label: 'Robustness & Refutation', icon: ShieldCheck },
      { path: '/why', label: 'Outcome Drivers', icon: HelpCircle },
    ],
  },
  {
    title: 'REPORTING',
    items: [
      { path: '/report', label: 'Research Reports', icon: FileText },
    ],
  },
  {
    title: 'SYSTEM',
    items: [
      { path: '/settings', label: 'Settings', icon: Settings },
    ],
  },
];

export const Sidebar: React.FC = () => {
  const { isDemoMode, setDemoMode } = useResearch();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({});

  const toggleSection = (title: string) => {
    setCollapsed((prev) => ({ ...prev, [title]: !prev[title] }));
  };

  const sidebarBody = (
    <div className="flex flex-col h-full bg-[#0c192c] text-slate-100 select-none">
      {/* Mode Switcher */}
      <div className="p-3 border-b border-slate-800/80 bg-[#081221]">
        <div className="text-[10px] uppercase font-bold tracking-wider text-slate-400 mb-1.5 flex items-center justify-between font-mono">
          <span>Data Track</span>
          <span className={`px-1.5 py-0.5 rounded text-[9px] font-semibold ${
            isDemoMode
              ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
              : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
          }`}>
            {isDemoMode ? 'Demo Track' : 'Real Track'}
          </span>
        </div>
        <div className="grid grid-cols-2 gap-1 bg-slate-950/70 p-1 rounded-lg border border-slate-800">
          <button
            onClick={() => setDemoMode(false)}
            className={`flex items-center justify-center gap-1 py-1.5 px-2 rounded text-xs font-medium transition-all ${
              !isDemoMode ? 'bg-emerald-700 text-white font-bold shadow-sm' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Real Data</span>
          </button>
          <button
            onClick={() => setDemoMode(true)}
            className={`flex items-center justify-center gap-1 py-1.5 px-2 rounded text-xs font-medium transition-all ${
              isDemoMode ? 'bg-amber-600 text-white font-bold shadow-sm' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <FlaskConical className="w-3.5 h-3.5" />
            <span>Demo</span>
          </button>
        </div>
      </div>

      {/* 7 Collapsible Research Sections */}
      <nav className="p-2.5 space-y-2 flex-1 overflow-y-auto">
        {SECTIONS.map((sec) => {
          const isCollapsed = !!collapsed[sec.title];
          return (
            <div key={sec.title} className="space-y-1">
              <button
                type="button"
                onClick={() => toggleSection(sec.title)}
                className="w-full flex items-center justify-between px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400 hover:text-slate-200 font-mono"
              >
                <span>{sec.title}</span>
                {isCollapsed ? <ChevronRight className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
              </button>
              {!isCollapsed && (
                <div className="space-y-0.5">
                  {sec.items.map((item) => {
                    const Icon = item.icon;
                    return (
                      <NavLink
                        key={item.path}
                        to={item.path}
                        end={item.path === '/'}
                        onClick={() => setMobileOpen(false)}
                        className={({ isActive }) =>
                          `flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs transition-all ${
                            isActive
                              ? 'bg-teal-600/20 text-teal-300 border border-teal-500/40 font-bold'
                              : 'text-slate-300 hover:text-white hover:bg-slate-800/70 font-medium'
                          }`
                        }
                      >
                        <Icon className="w-4 h-4 shrink-0 text-teal-400" />
                        <span className="truncate">{item.label}</span>
                      </NavLink>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="p-3 border-t border-slate-800/80 bg-[#081221] text-[10px] font-mono space-y-1 text-slate-400">
        <div className="flex items-center justify-between">
          <span>Jurisdiction</span>
          <span className="text-teal-400 font-bold">Maharashtra (36)</span>
        </div>
        <div className="flex items-center justify-between">
          <span>Panel Version</span>
          <span className="text-slate-200 font-bold">v2.0.0 (2006–2025)</span>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile Drawer Toggle */}
      <button
        type="button"
        onClick={() => setMobileOpen(!mobileOpen)}
        aria-label="Toggle navigation"
        className="lg:hidden fixed bottom-4 right-4 z-50 p-3 rounded-full bg-emerald-700 text-white shadow-lg"
      >
        {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
      </button>

      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex w-64 shrink-0 border-r border-slate-800 h-[calc(100vh-4rem)] sticky top-16 z-30 flex-col">
        {sidebarBody}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-40 flex">
          <div className="w-64 h-full shadow-2xl">{sidebarBody}</div>
          <div className="flex-1 bg-slate-950/60" onClick={() => setMobileOpen(false)} />
        </div>
      )}
    </>
  );
};
