import React from 'react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: '📊' },
  { id: 'mapper', label: 'Schema Mapper', icon: '🔄' },
  { id: 'validation', label: 'Validation Queue', icon: '✅' },
  { id: 'conflicts', label: 'Conflict Log', icon: '⚡' },
];

export default function Navbar({ activeTab, onTabChange, health }) {
  return (
    <nav className="glass-card sticky top-0 z-50 border-b border-border rounded-none" style={{ borderRadius: 0 }}>
      <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-3">
          <span className="text-2xl">🌉</span>
          <div>
            <h1 className="text-lg font-bold bg-gradient-to-r from-accent-bright to-info bg-clip-text text-transparent">
              Omni-Bridge AI
            </h1>
            <p className="text-[10px] text-text-muted tracking-widest uppercase">
              Interoperability Engine
            </p>
          </div>
        </div>

        {/* Nav Items */}
        <div className="flex items-center gap-1">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              id={`nav-${item.id}`}
              onClick={() => onTabChange(item.id)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 flex items-center gap-2
                ${activeTab === item.id
                  ? 'bg-accent/20 text-accent-bright border border-accent/30'
                  : 'text-text-secondary hover:text-text-primary hover:bg-bg-card'
                }`}
            >
              <span>{item.icon}</span>
              <span className="hidden md:inline">{item.label}</span>
            </button>
          ))}
        </div>

        {/* Status */}
        <div className="flex items-center gap-2 text-xs">
          <div className={`w-2 h-2 rounded-full ${health ? 'bg-success animate-pulse' : 'bg-danger'}`} />
          <span className="text-text-muted">
            {health ? (health.llm_available ? 'LLM Active' : 'Fuzzy Mode') : 'Offline'}
          </span>
        </div>
      </div>
    </nav>
  );
}
