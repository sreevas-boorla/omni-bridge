import React, { useState, useEffect } from 'react';
import { resolveConflict, getConflictLog } from '../services/api';

const DEMO_CONFLICT = {
  record_id: "SWS-2024-KA-000142",
  sws_data: {
    citizen_full_name: "Rajesh Kumar Singh",
    residential_address: "42, MG Road, 3rd Cross, Jayanagar, Bangalore - 560041",
    mobile_number: "+919876543210",
    current_status: "approved",
    land_area_hectares: 1.012,
  },
  legacy_data: {
    citizen_full_name: "Rajesh K. Singh",
    residential_address: "42, MG Road, Jayanagar",
    mobile_number: "9876543210",
    current_status: "PENDING_VERIFICATION",
    land_area_hectares: 1.1,
  },
  sws_timestamp: "2024-01-15T14:30:00Z",
  legacy_timestamp: "2024-01-15T10:00:00Z",
};

export default function ConflictLog() {
  const [log, setLog] = useState([]);
  const [loading, setLoading] = useState(true);
  const [resolving, setResolving] = useState(false);
  const [lastResult, setLastResult] = useState(null);
  const [showDemo, setShowDemo] = useState(false);

  const fetchLog = async () => {
    try {
      const res = await getConflictLog();
      setLog(res.data.conflicts || []);
    } catch (err) {
      console.error('Failed to fetch conflict log:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLog();
  }, []);

  const handleResolve = async () => {
    setResolving(true);
    try {
      const res = await resolveConflict(
        DEMO_CONFLICT.record_id,
        DEMO_CONFLICT.sws_data,
        DEMO_CONFLICT.legacy_data,
        DEMO_CONFLICT.sws_timestamp,
        DEMO_CONFLICT.legacy_timestamp,
      );
      setLastResult(res.data);
      await fetchLog();
    } catch (err) {
      console.error('Conflict resolution failed:', err);
    } finally {
      setResolving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-text-muted animate-pulse text-lg">Loading conflict log...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in-up">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-text-primary">Conflict Resolution Log</h2>
          <p className="text-text-secondary mt-1">
            When SWS and Legacy systems update the same record, conflicts are resolved using the SWS-timestamp-wins rule.
          </p>
        </div>
        <button
          onClick={() => setShowDemo(!showDemo)}
          className="px-4 py-2 text-sm rounded-lg bg-bg-card border border-border text-text-secondary hover:text-text-primary hover:border-border-bright transition-all"
        >
          ⚡ Demo Conflict
        </button>
      </div>

      {/* Demo Panel */}
      {showDemo && (
        <div className="glass-card p-5 animate-slide-in">
          <h3 className="text-sm font-semibold text-text-primary mb-4">🧪 Simulate a Conflict</h3>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-4">
            <div>
              <p className="text-xs text-text-muted mb-2 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-success" />
                SWS Data (Timestamp: {DEMO_CONFLICT.sws_timestamp})
              </p>
              <pre className="bg-bg-primary border border-border rounded-xl p-3 text-xs font-mono text-success overflow-auto max-h-40">
                {JSON.stringify(DEMO_CONFLICT.sws_data, null, 2)}
              </pre>
            </div>
            <div>
              <p className="text-xs text-text-muted mb-2 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-danger" />
                Legacy Data (Timestamp: {DEMO_CONFLICT.legacy_timestamp})
              </p>
              <pre className="bg-bg-primary border border-border rounded-xl p-3 text-xs font-mono text-danger overflow-auto max-h-40">
                {JSON.stringify(DEMO_CONFLICT.legacy_data, null, 2)}
              </pre>
            </div>
          </div>
          <button
            onClick={handleResolve}
            disabled={resolving}
            className={`px-6 py-2.5 rounded-xl text-sm font-semibold transition-all ${
              resolving
                ? 'bg-accent/30 text-accent-bright cursor-wait'
                : 'bg-accent hover:bg-accent-bright text-white shadow-lg shadow-accent/20'
            }`}
          >
            {resolving ? '⏳ Resolving...' : '⚡ Resolve Conflict'}
          </button>

          {/* Resolution Result */}
          {lastResult && (
            <div className="mt-4 p-4 rounded-xl bg-bg-secondary/50 border border-border animate-slide-in">
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-sm font-semibold text-text-primary">Resolution Result</h4>
                <span className="badge bg-success/20 text-success">
                  ✓ {lastResult.winning_system} Wins
                </span>
              </div>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-text-muted mb-2">Merged Record</p>
                  <pre className="bg-bg-primary border border-border rounded-xl p-3 text-xs font-mono text-accent-bright overflow-auto max-h-40">
                    {JSON.stringify(lastResult.merged_data, null, 2)}
                  </pre>
                </div>
                <div>
                  <p className="text-xs text-text-muted mb-2">
                    Conflicts Found: {lastResult.conflicts_found}
                  </p>
                  <div className="space-y-2">
                    {lastResult.conflict_details?.map((c, i) => (
                      <div key={i} className="p-3 rounded-lg bg-warning/5 border border-warning/20 text-xs">
                        <p className="font-semibold text-warning">{c.field_name}</p>
                        <div className="flex gap-4 mt-1 text-text-muted">
                          <span>SWS: <span className="text-success">{JSON.stringify(c.sws_value)}</span></span>
                          <span>Legacy: <span className="text-danger">{JSON.stringify(c.legacy_value)}</span></span>
                        </div>
                        <p className="mt-1 text-text-secondary">
                          → Resolved: <span className="text-accent-bright font-semibold">{JSON.stringify(c.resolved_value)}</span>
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Conflict History */}
      <div className="glass-card p-5">
        <h3 className="text-sm font-semibold text-text-primary mb-4">
          📋 Resolution History ({log.length} total)
        </h3>
        {log.length === 0 ? (
          <div className="text-center py-10 text-text-muted">
            <p className="text-4xl mb-3">🕊️</p>
            <p>No conflicts resolved yet. Use the demo above to simulate one.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {log.map((entry, i) => (
              <div
                key={i}
                className="flex items-center justify-between p-4 rounded-xl bg-bg-secondary/50 border border-border hover:border-border-bright transition-all animate-fade-in-up"
                style={{ animationDelay: `${i * 60}ms` }}
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-warning/10 flex items-center justify-center">⚡</div>
                  <div>
                    <p className="text-sm font-medium text-text-primary">
                      Record: <span className="font-mono text-accent-bright">{entry.record_id}</span>
                    </p>
                    <p className="text-xs text-text-muted">
                      {entry.conflicts_found} conflicts • Winner: {entry.winning_system}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <span className="badge bg-success/20 text-success">Resolved</span>
                  <p className="text-[10px] text-text-muted mt-1">
                    {entry.resolved_at ? new Date(entry.resolved_at).toLocaleString() : ''}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
