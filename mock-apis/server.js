/**
 * Omni-Bridge AI — Mock API Server
 * Express server simulating Legacy System A and Modern SWS B
 */

const express = require('express');
const cors = require('cors');

const legacyRoutes = require('./routes/legacySystemA');
const swsRoutes = require('./routes/swsSystemB');

const app = express();
const PORT = process.env.PORT || 3001;

// Middleware
app.use(cors());
app.use(express.json());

// Request logging
app.use((req, res, next) => {
  console.log(`[${new Date().toISOString()}] ${req.method} ${req.url}`);
  next();
});

// Health check
app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    service: 'omni-bridge-mock-apis',
    systems: ['Legacy System A', 'SWS System B'],
    uptime: process.uptime(),
  });
});

// Mount routes
app.use('/legacy', legacyRoutes);
app.use('/sws', swsRoutes);

// Root info
app.get('/', (req, res) => {
  res.json({
    service: 'Omni-Bridge Mock APIs',
    description: 'Simulated government system endpoints',
    endpoints: {
      legacy: {
        schema: 'GET /legacy/schema',
        records: 'GET /legacy/records',
        create: 'POST /legacy/records',
        update: 'PUT /legacy/records/:id',
      },
      sws: {
        schema: 'GET /sws/schema',
        records: 'GET /sws/records',
        create: 'POST /sws/records',
        update: 'PUT /sws/records/:id',
      },
    },
  });
});

// Start server
app.listen(PORT, '0.0.0.0', () => {
  console.log('='.repeat(60));
  console.log('  🏛️  Omni-Bridge Mock APIs — Running');
  console.log(`  📍 Port: ${PORT}`);
  console.log('  📂 Legacy System A: /legacy/*');
  console.log('  📂 SWS System B:    /sws/*');
  console.log('='.repeat(60));
});
