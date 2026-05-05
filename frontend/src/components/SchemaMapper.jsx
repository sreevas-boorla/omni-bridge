import React, { useState } from 'react';
import { translateSchema, translateData } from '../services/api';

// Pre-loaded demo schemas for quick testing
const DEMO_SOURCE = {
  ApplicantName: { type: "string", description: "Full name of the applicant" },
  DOB: { type: "string", description: "Date of birth in DD/MM/YYYY" },
  FatherName: { type: "string", description: "Father's name" },
  Address: { type: "string", description: "Residential address" },
  DistrictCode: { type: "integer", description: "District code number" },
  TalukaName: { type: "string", description: "Name of the taluka" },
  LandSurveyNumber: { type: "string", description: "Survey number of the land" },
  LandAreaAcres: { type: "number", description: "Land area in acres" },
  MobileNo: { type: "string", description: "10-digit mobile number" },
  ApplicationDate: { type: "string", description: "Date of application DD/MM/YYYY" },
};

const DEMO_TARGET = {
  citizen_full_name: { type: "string", description: "Full name of the citizen applicant" },
  date_of_birth: { type: "string", description: "Date of birth ISO 8601" },
  parent_guardian_name: { type: "string", description: "Parent or guardian name" },
  residential_address: { type: "string", description: "Complete residential address" },
  district_id: { type: "integer", description: "Standardized district identifier" },
  taluk_name: { type: "string", description: "Taluk/sub-district name" },
  survey_number: { type: "string", description: "Land survey identification number" },
  land_area_hectares: { type: "number", description: "Land area in hectares" },
  mobile_number: { type: "string", description: "Mobile with country code" },
  submission_date: { type: "string", description: "Submission datetime ISO 8601" },
};

const DEMO_DATA = {
  ApplicantName: "Rajesh Kumar Singh",
  DOB: "15/08/1990",
  FatherName: "Suresh Kumar Singh",
  Address: "42, MG Road, Jayanagar, Bangalore",
  DistrictCode: 572,
  TalukaName: "Bangalore South",
  LandSurveyNumber: "SY-142/3A",
  LandAreaAcres: 2.5,
  MobileNo: "9876543210",
  ApplicationDate: "10/01/2024",
};

export default function SchemaMapper() {
  const [sourceSchema, setSourceSchema] = useState(JSON.stringify(DEMO_SOURCE, null, 2));
  const [targetSchema, setTargetSchema] = useState(JSON.stringify(DEMO_TARGET, null, 2));
  const [result, setResult] = useState(null);
  const [translatedData, setTranslatedData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleTranslate = async () => {
    setLoading(true);
    setError('');
    setResult(null);
    setTranslatedData(null);

    try {
      const source = JSON.parse(sourceSchema);
      const target = JSON.parse(targetSchema);
      const res = await translateSchema(source, target);
      setResult(res.data);
    } catch (err) {
      if (err instanceof SyntaxError) {
        setError('Invalid JSON in schema input. Please check your syntax.');
      } else {
        setError(err.response?.data?.detail || err.message || 'Translation failed');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDataTranslation = async () => {
    if (!result?.mapping_id) return;
    try {
      const res = await translateData(result.mapping_id, DEMO_DATA);
      setTranslatedData(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Data translation failed');
    }
  };

  const loadDemoSchemas = () => {
    setSourceSchema(JSON.stringify(DEMO_SOURCE, null, 2));
    setTargetSchema(JSON.stringify(DEMO_TARGET, null, 2));
    setResult(null);
    setTranslatedData(null);
    setError('');
  };

  const confidenceColor = (conf) => {
    if (conf >= 0.85) return '#10b981';
    if (conf >= 0.6) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="space-y-6 animate-fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-text-primary">Schema Mapper</h2>
          <p className="text-text-secondary mt-1">
            Input two JSON schemas and let the AI generate field mappings.
          </p>
        </div>
        <button
          onClick={loadDemoSchemas}
          className="px-4 py-2 text-sm rounded-lg bg-bg-card border border-border text-text-secondary hover:text-text-primary hover:border-border-bright transition-all"
        >
          📋 Load Demo
        </button>
      </div>

      {/* Schema Inputs */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="glass-card p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-3 h-3 rounded-full bg-danger" />
            <h3 className="text-sm font-semibold text-text-primary">Legacy System A — Source Schema</h3>
          </div>
          <textarea
            id="source-schema-input"
            value={sourceSchema}
            onChange={(e) => setSourceSchema(e.target.value)}
            className="w-full h-64 bg-bg-primary border border-border rounded-xl p-4 text-sm font-mono text-text-primary resize-none focus:outline-none focus:border-accent/50 transition-colors"
            placeholder="Paste source JSON schema..."
          />
        </div>

        <div className="glass-card p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-3 h-3 rounded-full bg-success" />
            <h3 className="text-sm font-semibold text-text-primary">SWS System B — Target Schema</h3>
          </div>
          <textarea
            id="target-schema-input"
            value={targetSchema}
            onChange={(e) => setTargetSchema(e.target.value)}
            className="w-full h-64 bg-bg-primary border border-border rounded-xl p-4 text-sm font-mono text-text-primary resize-none focus:outline-none focus:border-accent/50 transition-colors"
            placeholder="Paste target JSON schema..."
          />
        </div>
      </div>

      {/* Translate Button */}
      <div className="flex justify-center">
        <button
          id="translate-btn"
          onClick={handleTranslate}
          disabled={loading}
          className={`px-8 py-3 rounded-xl text-sm font-semibold transition-all duration-300
            ${loading
              ? 'bg-accent/30 text-accent-bright cursor-wait'
              : 'bg-accent hover:bg-accent-bright text-white shadow-lg shadow-accent/20 hover:shadow-accent/40 animate-pulse-glow'
            }`}
        >
          {loading ? (
            <span className="flex items-center gap-2">
              <svg className="w-4 h-4 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Running LangGraph Agent...
            </span>
          ) : '🤖 Run Semantic Translation'}
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="glass-card p-4 border-danger/30 bg-danger/5">
          <p className="text-danger text-sm">❌ {error}</p>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-4 animate-slide-in">
          {/* Summary Bar */}
          <div className="glass-card p-5">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div className="flex items-center gap-4">
                <div className="text-3xl">{result.flagged_for_review ? '🚩' : '✅'}</div>
                <div>
                  <h3 className="font-semibold text-text-primary">
                    Mapping ID: <span className="font-mono text-accent-bright">{result.mapping_id}</span>
                  </h3>
                  <p className="text-xs text-text-muted mt-1">{result.llm_reasoning}</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm text-text-muted">Overall Confidence</p>
                <p className="text-2xl font-bold" style={{ color: confidenceColor(result.overall_confidence) }}>
                  {(result.overall_confidence * 100).toFixed(1)}%
                </p>
                <span className={`badge mt-1 ${
                  result.flagged_for_review ? 'bg-warning/20 text-warning' : 'bg-success/20 text-success'
                }`}>
                  {result.flagged_for_review ? '⚠ Needs Review' : '✓ Auto-Approved'}
                </span>
              </div>
            </div>
          </div>

          {/* Mapping Table */}
          <div className="glass-card p-5 overflow-x-auto">
            <h3 className="text-sm font-semibold text-text-primary mb-4">Field Mappings</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-text-muted text-xs uppercase tracking-wider">
                  <th className="text-left pb-3 pl-3">Source Field</th>
                  <th className="text-center pb-3">→</th>
                  <th className="text-left pb-3">Target Field</th>
                  <th className="text-center pb-3">Confidence</th>
                  <th className="text-left pb-3 pr-3">Reasoning</th>
                </tr>
              </thead>
              <tbody>
                {result.mappings?.map((m, i) => (
                  <tr
                    key={i}
                    className="border-t border-border/50 hover:bg-bg-card-hover/30 transition-colors animate-fade-in-up"
                    style={{ animationDelay: `${i * 50}ms` }}
                  >
                    <td className="py-3 pl-3">
                      <code className="text-danger font-mono text-xs bg-danger/10 px-2 py-1 rounded">
                        {m.source_field}
                      </code>
                    </td>
                    <td className="text-center text-accent-bright">→</td>
                    <td className="py-3">
                      <code className={`font-mono text-xs px-2 py-1 rounded ${
                        m.target_field === 'UNMAPPED'
                          ? 'text-danger bg-danger/10'
                          : 'text-success bg-success/10'
                      }`}>
                        {m.target_field}
                      </code>
                    </td>
                    <td className="py-3 text-center">
                      <div className="flex items-center justify-center gap-2">
                        <div className="confidence-bar w-16">
                          <div
                            className="confidence-fill"
                            style={{
                              width: `${m.confidence * 100}%`,
                              background: `linear-gradient(90deg, ${confidenceColor(m.confidence)}, ${confidenceColor(m.confidence)}dd)`,
                            }}
                          />
                        </div>
                        <span className="text-xs font-medium" style={{ color: confidenceColor(m.confidence) }}>
                          {(m.confidence * 100).toFixed(0)}%
                        </span>
                      </div>
                    </td>
                    <td className="py-3 pr-3 text-xs text-text-muted max-w-xs truncate">
                      {m.reasoning}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Data Translation Demo */}
          <div className="glass-card p-5">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-semibold text-text-primary">🧪 Test Data Translation</h3>
              <button
                id="test-data-btn"
                onClick={handleDataTranslation}
                className="px-4 py-2 text-xs rounded-lg bg-info/20 text-info border border-info/30 hover:bg-info/30 transition-all"
              >
                Translate Sample Record
              </button>
            </div>

            {translatedData && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-4 animate-slide-in">
                <div>
                  <p className="text-xs text-text-muted mb-2 font-semibold">📥 Source Data (Legacy)</p>
                  <pre className="bg-bg-primary border border-border rounded-xl p-4 text-xs font-mono text-danger overflow-auto max-h-60">
                    {JSON.stringify(translatedData.source_data, null, 2)}
                  </pre>
                </div>
                <div>
                  <p className="text-xs text-text-muted mb-2 font-semibold">📤 Translated Data (SWS)</p>
                  <pre className="bg-bg-primary border border-border rounded-xl p-4 text-xs font-mono text-success overflow-auto max-h-60">
                    {JSON.stringify(translatedData.translated_data, null, 2)}
                  </pre>
                  <p className="text-xs text-text-muted mt-2">
                    ✅ {translatedData.fields_translated} fields translated, {translatedData.fields_skipped} skipped
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
