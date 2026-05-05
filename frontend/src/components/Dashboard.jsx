import React, { useState, useEffect } from 'react';
import { getValidationStats } from '../services/api';

const STAT_CARDS = [
  { key: 'total_translations', label: 'Total Translations', icon: '🔄', color: 'accent' },
  { key: 'auto_approved', label: 'Auto-Approved', icon: '✨', color: 'success' },
  { key: 'flagged_for_review', label: 'Flagged for Review', icon: '🚩', color: 'warning' },
  { key: 'human_approved', label: 'Human Approved', icon: '✅', color: 'info' },
  { key: 'conflicts_resolved', label: 'Conflicts Resolved', icon: '⚡', color: 'danger' },
  { key: 'avg_confidence', label: 'Avg Confidence', icon: '📈', color: 'accent' },
];

const COLOR_MAP = {
  accent: { bg: 'rgba(99,102,241,0.1)', border: 'rgba(99,102,241,0.3)', text: '#818cf8' },
  success: { bg: 'rgba(16,185,129,0.1)', border: 'rgba(16,185,129,0.3)', text: '#10b981' },
  warning: { bg: 'rgba(245,158,11,0.1)', border: 'rgba(245,158,11,0.3)', text: '#f59e0b' },
  danger: { bg: 'rgba(239,68,68,0.1)', border: 'rgba(239,68,68,0.3)', text: '#ef4444' },
  info: { bg: 'rgba(59,130,246,0.1)', border: 'rgba(59,130,246,0.3)', text: '#3b82f6' },
};

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchStats = async () => {
    try {
      const res = await getValidationStats();
      setStats(res.data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 5000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-text-muted animate-pulse text-lg">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in-up">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-text-primary">System Overview</h2>
        <p className="text-text-secondary mt-1">
          Real-time monitoring of schema translations, validations, and conflict resolutions.
        </p>
      </div>

      {/* Stat Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {STAT_CARDS.map((card, i) => {
          const colors = COLOR_MAP[card.color];
          const value = stats?.[card.key] ?? 0;
          const displayValue = card.key === 'avg_confidence'
            ? `${(value * 100).toFixed(1)}%`
            : value;

          return (
            <div
              key={card.key}
              className="glass-card p-6 animate-fade-in-up"
              style={{
                animationDelay: `${i * 80}ms`,
                background: colors.bg,
                borderColor: colors.border,
              }}
            >
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-text-muted text-sm font-medium">{card.label}</p>
                  <p className="text-3xl font-bold mt-2" style={{ color: colors.text }}>
                    {displayValue}
                  </p>
                </div>
                <span className="text-3xl opacity-60">{card.icon}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Recent Translations */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-text-primary mb-4">Recent Translations</h3>
        {stats?.recent_translations?.length > 0 ? (
          <div className="space-y-3">
            {stats.recent_translations.map((t, i) => (
              <div
                key={t.mapping_id || i}
                className="flex items-center justify-between p-4 rounded-xl bg-bg-secondary/50 border border-border hover:border-border-bright transition-all"
              >
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-accent/10 flex items-center justify-center text-lg">
                    🔗
                  </div>
                  <div>
                    <p className="text-sm font-medium text-text-primary">
                      {t.source_system} → {t.target_system}
                    </p>
                    <p className="text-xs text-text-muted">
                      {t.mappings?.length || 0} fields • ID: {t.mapping_id}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <p className="text-sm font-semibold" style={{
                      color: t.overall_confidence >= 0.85 ? '#10b981' : '#f59e0b'
                    }}>
                      {(t.overall_confidence * 100).toFixed(1)}%
                    </p>
                    <div className="confidence-bar w-20 mt-1">
                      <div
                        className="confidence-fill"
                        style={{
                          width: `${t.overall_confidence * 100}%`,
                          background: t.overall_confidence >= 0.85
                            ? 'linear-gradient(90deg, #10b981, #34d399)'
                            : 'linear-gradient(90deg, #f59e0b, #fbbf24)',
                        }}
                      />
                    </div>
                  </div>
                  <span className={`badge ${
                    t.status === 'auto_approved' ? 'bg-success/20 text-success'
                    : t.status === 'approved' ? 'bg-info/20 text-info'
                    : t.status === 'rejected' ? 'bg-danger/20 text-danger'
                    : 'bg-warning/20 text-warning'
                  }`}>
                    {t.status?.replace('_', ' ') || 'pending'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12 text-text-muted">
            <p className="text-4xl mb-3">📭</p>
            <p>No translations yet. Use the Schema Mapper to create one.</p>
          </div>
        )}
      </div>

      {/* Architecture Info */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-text-primary mb-4">🏗️ Architecture</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[
            { title: 'Legacy System A', desc: 'Karnataka Revenue Dept (est. 2008)', tech: 'Old schema: ApplicantName, DOB...', color: '#ef4444' },
            { title: 'Omni-Bridge AI', desc: 'LangGraph Agentic Middleware', tech: 'Semantic Translation + HITL', color: '#6366f1' },
            { title: 'SWS System B', desc: 'Single Window System (est. 2023)', tech: 'Modern: citizen_full_name, date_of_birth...', color: '#10b981' },
          ].map((sys, i) => (
            <div key={i} className="p-4 rounded-xl bg-bg-secondary/50 border border-border text-center">
              <div className="w-12 h-12 rounded-xl mx-auto mb-3 flex items-center justify-center"
                style={{ background: `${sys.color}15`, border: `1px solid ${sys.color}40` }}>
                <span className="text-xl">{i === 0 ? '🏛️' : i === 1 ? '🤖' : '🖥️'}</span>
              </div>
              <h4 className="font-semibold text-sm" style={{ color: sys.color }}>{sys.title}</h4>
              <p className="text-xs text-text-muted mt-1">{sys.desc}</p>
              <p className="text-[10px] text-text-muted mt-2 font-mono">{sys.tech}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
