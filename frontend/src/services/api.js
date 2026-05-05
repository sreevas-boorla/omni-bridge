/**
 * Omni-Bridge AI — API Service Layer
 * Centralized API calls to the FastAPI backend.
 */

import axios from 'axios';

// In Docker: proxy handles /api -> backend:8000
// Local dev: change baseURL to http://localhost:8000
const api = axios.create({
  baseURL: window.location.hostname === 'localhost' 
    ? 'http://localhost:8000' 
    : '',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// ─── Health ─────────────────────────────────────────────────────

export const checkHealth = () => api.get('/health');

// ─── Schema Translation ────────────────────────────────────────

export const translateSchema = (sourceSchema, targetSchema, sourceName = 'Legacy System A', targetName = 'SWS System B') =>
  api.post('/api/translate/schema', {
    source_schema: sourceSchema,
    target_schema: targetSchema,
    source_system_name: sourceName,
    target_system_name: targetName,
  });

export const translateData = (mappingId, sourceData) =>
  api.post('/api/translate/data', {
    mapping_id: mappingId,
    source_data: sourceData,
  });

export const getMappings = () => api.get('/api/translate/mappings');
export const getMapping = (id) => api.get(`/api/translate/mappings/${id}`);

// ─── Validation Queue ──────────────────────────────────────────

export const getValidationQueue = () => api.get('/api/validate/queue');

export const submitValidationAction = (mappingId, action, fieldIndex = null, newTargetField = null, notes = '') =>
  api.post('/api/validate/action', {
    mapping_id: mappingId,
    action,
    field_index: fieldIndex,
    new_target_field: newTargetField,
    reviewer_notes: notes,
  });

export const getValidationStats = () => api.get('/api/validate/stats');
export const getValidationHistory = () => api.get('/api/validate/history');

// ─── Conflict Resolution ───────────────────────────────────────

export const resolveConflict = (recordId, swsData, legacyData, swsTimestamp, legacyTimestamp) =>
  api.post('/api/conflict/resolve', {
    record_id: recordId,
    sws_data: swsData,
    legacy_data: legacyData,
    sws_timestamp: swsTimestamp,
    legacy_timestamp: legacyTimestamp,
  });

export const getConflictLog = () => api.get('/api/conflict/log');

export default api;
