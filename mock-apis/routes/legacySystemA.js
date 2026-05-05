/**
 * Omni-Bridge AI — Mock Legacy System A Routes
 * Simulates a Karnataka government legacy land registration system
 * with old-style field naming and date formats.
 */

const express = require('express');
const { v4: uuidv4 } = require('uuid');
const router = express.Router();

// Load initial data
let records = require('../data/legacyRecords.json');

// ─── Legacy Schema Definition ───────────────────────────────────────

const LEGACY_SCHEMA = {
  ApplicationID: { type: "string", description: "Unique application identifier" },
  ApplicantName: { type: "string", description: "Full name of the applicant" },
  DOB: { type: "string", description: "Date of birth in DD/MM/YYYY format" },
  FatherName: { type: "string", description: "Father's name of applicant" },
  Address: { type: "string", description: "Residential address" },
  DistrictCode: { type: "integer", description: "Numeric district code" },
  TalukaName: { type: "string", description: "Name of the taluka" },
  LandSurveyNumber: { type: "string", description: "Survey number of the land parcel" },
  LandAreaAcres: { type: "number", description: "Land area in acres" },
  ApplicationDate: { type: "string", description: "Date of application DD/MM/YYYY" },
  Status: { type: "string", description: "Application status code" },
  MobileNo: { type: "string", description: "10-digit mobile number" },
  AadhaarLast4: { type: "string", description: "Last 4 digits of Aadhaar" },
};

// ─── Routes ─────────────────────────────────────────────────────────

// GET schema definition
router.get('/schema', (req, res) => {
  res.json({
    system: "Legacy System A",
    system_type: "legacy",
    department: "Revenue Department, Karnataka",
    description: "Land Registration & Mutation System (est. 2008)",
    schema: LEGACY_SCHEMA,
  });
});

// GET all records
router.get('/records', (req, res) => {
  res.json({
    system: "Legacy System A",
    total: records.length,
    records: records,
  });
});

// GET single record
router.get('/records/:id', (req, res) => {
  const record = records.find(r => r.ApplicationID === req.params.id);
  if (!record) {
    return res.status(404).json({ error: "Record not found" });
  }
  res.json(record);
});

// POST create new record
router.post('/records', (req, res) => {
  const newRecord = {
    ApplicationID: `KA-LAND-2024-${String(records.length + 145).padStart(5, '0')}`,
    ...req.body,
    _receivedAt: new Date().toISOString(),
    _source: "omni-bridge-translation",
  };
  records.push(newRecord);
  res.status(201).json({
    message: "Record created in Legacy System A",
    record: newRecord,
  });
});

// PUT update record
router.put('/records/:id', (req, res) => {
  const index = records.findIndex(r => r.ApplicationID === req.params.id);
  if (index === -1) {
    return res.status(404).json({ error: "Record not found" });
  }
  records[index] = {
    ...records[index],
    ...req.body,
    _lastUpdated: new Date().toISOString(),
  };
  res.json({
    message: "Record updated in Legacy System A",
    record: records[index],
  });
});

module.exports = router;
