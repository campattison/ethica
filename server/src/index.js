const express = require('express');
const cors = require('cors');
const path = require('path');
const fs = require('fs');
const promptRegistry = require('./prompts/registry');
const cliBridge = require('./services/cli-bridge');
const sessionManager = require('./services/session-manager');

const SAVES_DIR = path.join(__dirname, '../saves');
const SAVE_FILE = path.join(SAVES_DIR, 'ethica_save.json');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Serve the Phaser client from ../client
app.use(express.static(path.join(__dirname, '../../client')));

// Load prompts
promptRegistry.load();

// Routes
app.use('/api/dialogue', require('./routes/dialogue'));
app.use('/api/battle', require('./routes/battle'));
app.use('/api/quiz', require('./routes/quiz'));

// Health check / status
app.get('/api/status', (req, res) => {
  res.json({
    status: 'ok',
    philosophers: promptRegistry.listPhilosophers(),
    cli: cliBridge.getStatus(),
    sessions: sessionManager.getStats(),
  });
});

// CLI test endpoint
app.get('/api/test-cli', async (req, res) => {
  try {
    const response = await cliBridge.queryClaudeRaw('Say "ETHICA CLI BRIDGE OPERATIONAL" and nothing else.', {
      timeout: 15000,
    });
    res.json({ ok: true, response });
  } catch (err) {
    res.status(500).json({ ok: false, error: err.message });
  }
});

// ── Save/Load endpoints ──────────────────────────────────
app.post('/api/save', (req, res) => {
  try {
    if (!fs.existsSync(SAVES_DIR)) fs.mkdirSync(SAVES_DIR, { recursive: true });
    const saveData = { ...req.body, savedAt: new Date().toISOString() };
    fs.writeFileSync(SAVE_FILE, JSON.stringify(saveData, null, 2));
    res.json({ ok: true, savedAt: saveData.savedAt });
  } catch (err) {
    console.error('Save error:', err.message);
    res.status(500).json({ ok: false, error: err.message });
  }
});

app.get('/api/save', (req, res) => {
  try {
    if (!fs.existsSync(SAVE_FILE)) {
      return res.json({ ok: true, data: null });
    }
    const raw = fs.readFileSync(SAVE_FILE, 'utf-8');
    res.json({ ok: true, data: JSON.parse(raw) });
  } catch (err) {
    console.error('Load error:', err.message);
    res.status(500).json({ ok: false, error: err.message });
  }
});

// Fallback: serve client for non-API routes (Express 5 wildcard syntax)
app.get('/{*splat}', (req, res) => {
  if (!req.path.startsWith('/api')) {
    res.sendFile(path.join(__dirname, '../../client/index.html'));
  }
});

app.listen(PORT, () => {
  console.log(`ETHICA server running on http://localhost:${PORT}`);
  console.log(`Loaded ${promptRegistry.listPhilosophers().length} philosopher prompts`);
  console.log(`CLI bridge: max ${cliBridge.getStatus().maxConcurrent} concurrent processes`);
});
