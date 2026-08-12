import React, { useState } from 'react';
import { Activity, Database, History, FileText, HelpCircle, ArrowLeftRight, Mic, LayoutGrid, MoreHorizontal } from 'lucide-react';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  geminiActive?: boolean;
  historyCount?: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  historyCount = 0
}) => {
  const [showModuleMenu, setShowModuleMenu] = useState<boolean>(false);
  const navItems = [
    { id: 'home', label: 'Home', icon: LayoutGrid },
    { id: 'dashboard', label: 'RIR Inspector', icon: Activity },
    { id: 'live-mic', label: 'Live Audio', icon: Mic },
    { id: 'compare', label: 'Compare Audio', icon: ArrowLeftRight },
    { id: 'benchmarks', label: 'Benchmarks', icon: Database },
    { id: 'history', label: 'History', icon: History, badge: historyCount },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'docs', label: 'RIR Guide', icon: HelpCircle },
  ];

  return (
    <header id="main-navbar" className="glass-panel sticky top-0 z-40 px-4 py-3 flex flex-col lg:flex-row items-center justify-between border-b border-white/15 text-slate-100 backdrop-blur-2xl gap-3">
      {/* Logo & Brand */}
      <div className="flex items-center space-x-3 w-full lg:w-auto justify-between lg:justify-start">
        <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('home')}>
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-red-600 via-red-500 to-rose-500 flex items-center justify-center shadow-lg shadow-red-500/30 ring-1 ring-white/20">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-extrabold tracking-tight bg-gradient-to-r from-white via-red-200 to-red-400 bg-clip-text text-transparent drop-shadow-sm">
                ACOUSTIC
              </h1>
              <span className="text-[10px] uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-red-500/10 text-red-200 border border-red-400/30 font-bold backdrop-blur-md">
                RIR Detection
              </span>
            </div>
            <p className="text-xs text-slate-400 font-medium">
              Deepfake audio detection using room impulse response.
            </p>
          </div>
        </div>
      </div>

      {/* Hidden 3-Dot Module Menu */}
      <div className="relative flex items-center justify-end w-full lg:w-auto">
        <button
          onClick={() => setShowModuleMenu((show) => !show)}
          className="px-3 py-2 rounded-full bg-white/10 hover:bg-white/15 border border-white/15 text-slate-200 flex items-center justify-center transition-all shadow-inner"
          aria-label="Open module menu"
        >
          <MoreHorizontal className="w-5 h-5" />
        </button>
        {showModuleMenu && (
          <div className="absolute right-0 top-14 w-72 rounded-3xl bg-slate-950/95 border border-white/10 shadow-2xl backdrop-blur-xl overflow-hidden z-50">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    setActiveTab(item.id);
                    setShowModuleMenu(false);
                  }}
                  className={`w-full text-left px-4 py-3 flex items-center gap-3 transition-all ${
                    isActive
                      ? 'bg-red-500/15 text-white'
                      : 'text-slate-300 hover:bg-white/5 hover:text-white'
                  }`}
                >
                  <Icon className="w-4 h-4 text-red-300" />
                  <span className="text-sm font-semibold">{item.label}</span>
                  {item.badge !== undefined && item.badge > 0 && (
                    <span className="ml-auto text-[11px] font-semibold px-2 py-1 rounded-full bg-red-500/10 text-red-200 border border-red-400/20">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>
    </header>
  );
};

