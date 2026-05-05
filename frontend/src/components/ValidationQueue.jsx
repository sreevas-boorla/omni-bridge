import React, { useState, useEffect } from 'react';
import { getValidationQueue, submitValidationAction } from '../services/api';

export default function ValidationQueue() {
  const [queue, setQueue] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);
  const [editState, setEditState] = useState(null); // { mappingId, fieldIndex, value }
  const [message, setMessage] = useState('');

  const fetchQueue = async () => {
    try {
      const res = await getValidationQueue();
      setQueue(res.data.queue || []);
    } catch (err) {
      console.error('Failed to fetch queue:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQueue();
    const interval = setInterval(fetchQueue, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleAction = async (mappingId, action, fieldIndex = null, newField = null) => {
    setActionLoading(`${mappingId}-${action}-${fieldIndex}`);
    try {
      await submitValidationAction(mappingId, action, fieldIndex, newField);
      setMessage(`✅ ${action.charAt(0).toUpperCase() + action.slice(1)} action applied to ${mappingId}`);
      setEditState(null);
      await fetchQueue();
    } catch (err) {
      setMessage(`❌ Action failed: ${err.response?.data?.detail || err.message}`);
    } finally {
      setActionLoading(null);
      setTimeout(() => setMessage(''), 4000);
    }
  };

  const confidenceColor = (conf) => {
    if (conf >= 0.85) return '#10b981';
    if (conf >= 0.6) return '#f59e0b';
    return '#ef4444';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-text-muted animate-pulse text-lg">Loading validation queue...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in-up">
      <div>
        <h2 className="text-2xl font-bold text-text-primary">Validation Queue</h2>
        <p className="text-text-secondary mt-1">
          Review and approve AI-generated mappings with confidence below 85%.
        </p>
      </div>

      {/* Message Toast */}
      {message && (
        <div className={`glass-card p-3 text-sm animate-slide-in ${
          message.startsWith('✅') ? 'border-success/30 bg-success/5 text-success' : 'border-danger/30 bg-danger/5 text-danger'
        }`}>
          {message}
        </div>
      )}

      {/* Queue Items */}
      {queue.length === 0 ? (
        <div className="glass-card p-12 text-center">
          <p className="text-5xl mb-4">✨</p>
          <h3 className="text-lg font-semibold text-text-primary">Queue is Clear</h3>
          <p className="text-text-muted mt-2 text-sm">
            No mappings pending review. All translations are either auto-approved or already reviewed.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {queue.map((item) => (
            <div key={item.mapping_id} className="glass-card p-5 animate-slide-in">
              {/* Item Header */}
              <div className="flex items-center justify-between mb-4 pb-4 border-b border-border/50">
                <div className="flex items-center gap-3">
                  <span className="text-2xl">🚩</span>
                  <div>
                    <h3 className="font-semibold text-text-primary">
                      {item.source_system} → {item.target_system}
                    </h3>
                    <p className="text-xs text-text-muted font-mono">
                      ID: {item.mapping_id} • Queued: {item.queued_at || 'N/A'}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <p className="text-lg font-bold" style={{ color: confidenceColor(item.overall_confidence) }}>
                    {(item.overall_confidence * 100).toFixed(1)}%
                  </p>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleAction(item.mapping_id, 'approve')}
                      disabled={!!actionLoading}
                      className="px-3 py-1.5 text-xs rounded-lg bg-success/20 text-success border border-success/30 hover:bg-success/30 transition-all disabled:opacity-50"
                    >
                      ✓ Approve All
                    </button>
                    <button
                      onClick={() => handleAction(item.mapping_id, 'reject')}
                      disabled={!!actionLoading}
                      className="px-3 py-1.5 text-xs rounded-lg bg-danger/20 text-danger border border-danger/30 hover:bg-danger/30 transition-all disabled:opacity-50"
                    >
                      ✕ Reject
                    </button>
                  </div>
                </div>
              </div>

              {/* Field Mappings */}
              <div className="space-y-2">
                {item.mappings?.map((m, fi) => (
                  <div
                    key={fi}
                    className={`flex items-center gap-3 p-3 rounded-xl transition-all ${
                      m.confidence < 0.85
                        ? 'bg-warning/5 border border-warning/20'
                        : 'bg-bg-secondary/30 border border-transparent'
                    }`}
                  >
                    <code className="text-xs font-mono text-danger bg-danger/10 px-2 py-1 rounded min-w-[140px]">
                      {m.source_field}
                    </code>
                    <span className="text-accent-bright text-sm">→</span>

                    {editState?.mappingId === item.mapping_id && editState?.fieldIndex === fi ? (
                      <div className="flex items-center gap-2 flex-1">
                        <input
                          type="text"
                          value={editState.value}
                          onChange={(e) => setEditState({ ...editState, value: e.target.value })}
                          className="flex-1 bg-bg-primary border border-accent/50 rounded-lg px-3 py-1 text-xs font-mono text-text-primary focus:outline-none"
                          autoFocus
                        />
                        <button
                          onClick={() => handleAction(item.mapping_id, 'edit', fi, editState.value)}
                          className="px-2 py-1 text-xs rounded bg-success/20 text-success"
                        >
                          Save
                        </button>
                        <button
                          onClick={() => setEditState(null)}
                          className="px-2 py-1 text-xs rounded bg-danger/20 text-danger"
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <>
                        <code className="text-xs font-mono text-success bg-success/10 px-2 py-1 rounded min-w-[140px]">
                          {m.target_field}
                        </code>
                        <div className="flex items-center gap-2 ml-auto">
                          <div className="confidence-bar w-12">
                            <div
                              className="confidence-fill"
                              style={{
                                width: `${m.confidence * 100}%`,
                                background: confidenceColor(m.confidence),
                              }}
                            />
                          </div>
                          <span className="text-xs font-mono" style={{ color: confidenceColor(m.confidence) }}>
                            {(m.confidence * 100).toFixed(0)}%
                          </span>
                          {m.confidence < 0.85 && (
                            <button
                              onClick={() => setEditState({
                                mappingId: item.mapping_id,
                                fieldIndex: fi,
                                value: m.target_field,
                              })}
                              className="px-2 py-1 text-[10px] rounded bg-info/20 text-info hover:bg-info/30 transition-all"
                            >
                              ✏ Edit
                            </button>
                          )}
                        </div>
                      </>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
