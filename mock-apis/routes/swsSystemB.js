/**
 * Omni-Bridge AI — Mock SWS System B Routes
 * Simulates a modern Single Window System with standardized
 * field naming, ISO dates, and structured data.
 */

const express = require('express');
const { v4: uuidv4 } = require('uuid');
const router = express.Router();

// Load initial data
let records = require('../data/swsRecords.json');

// ─── SWS Schema Definition ─────────────────────────────────────────

const SWS_SCHEMA = {
  application_ref: { type: "string", description: "Unique application reference number" },
  citizen_full_name: { type: "string", description: "Full name of the citizen applicant" },
  date_of_birth: { type: "string", description: "Date of birth in ISO 8601 format (YYYY-MM-DD)" },
  parent_guardian_name: { type: "string", description: "Name of parent or guardian" },
  residential_address: { type: "string", description: "Complete residential address with pincode" },
  district_id: { type: "integer", description: "Standardized district identifier" },
  taluk_name: { type: "string", description: "Taluk/sub-district name" },
  survey_number: { type: "string", description: "Land survey identification number" },
  land_area_hectares: { type: "number", description: "Land area in hectares" },
  submission_date: { type: "string", description: "Application submission datetime ISO 8601" },
  current_status: { type: "string", description: "Current application processing status" },
  mobile_number: { type: "string", description: "Mobile number with country code" },
  aadhaar_masked: { type: "string", description: "Masked Aadhaar number (XXXX-XXXX-last4)" },
  service_type: { type: "string", description: "Type of government service requested" },
  department_code: { type: "string", description: "Department identifier code" },
};

// ─── Routes ─────────────────────────────────────────────────────────

// GET schema definition
router.get('/schema', (req, res) => {
  res.json({
    system: "SWS System B",
    system_type: "modern",
    department: "Single Window System, Government of Karnataka",
    description: "Unified Service Delivery Platform (est. 2023)",
    schema: SWS_SCHEMA,
  });
});

// GET all records
router.get('/records', (req, res) => {
  res.json({
    system: "SWS System B",
    total: records.length,
    records: records,
  });
});

// GET single record
router.get('/records/:id', (req, res) => {
  const record = records.find(r => r.application_ref === req.params.id);
  if (!record) {
    return res.status(404).json({ error: "Record not found" });
  }
  res.json(record);
});

// POST create new record
router.post('/records', (req, res) => {
  const newRecord = {
    application_ref: `SWS-2024-KA-${String(records.length + 145).padStart(6, '0')}`,
    ...req.body,
    _received_at: new Date().toISOString(),
    _source: "omni-bridge-translation",
  };
  records.push(newRecord);
  res.status(201).json({
    message: "Record created in SWS System B",
    record: newRecord,
  });
});

// PUT update record
router.put('/records/:id', (req, res) => {
  const index = records.findIndex(r => r.application_ref === req.params.id);
  if (index === -1) {
    return res.status(404).json({ error: "Record not found" });
  }
  records[index] = {
    ...records[index],
    ...req.body,
    _last_updated: new Date().toISOString(),
  };
  res.json({
    message: "Record updated in SWS System B",
    record: records[index],
  });
});

module.exports = router;
