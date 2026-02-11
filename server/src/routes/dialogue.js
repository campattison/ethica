const express = require('express');
const router = express.Router();
const cliBridge = require('../services/cli-bridge');
const sessionManager = require('../services/session-manager');
const promptRegistry = require('../prompts/registry');

/**
 * POST /api/dialogue
 * SSE endpoint for philosopher dialogue.
 * Body: { playerId, philosopherId, message }
 */
router.post('/', (req, res) => {
  const { playerId = 'default', philosopherId, message } = req.body;

  if (!philosopherId || !message) {
    return res.status(400).json({ error: 'philosopherId and message required' });
  }

  const systemPrompt = promptRegistry.getPrompt(philosopherId);
  if (!systemPrompt) {
    return res.status(404).json({ error: `No prompt found for philosopher: ${philosopherId}` });
  }

  // Set up SSE
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    Connection: 'keep-alive',
    'Access-Control-Allow-Origin': '*',
  });

  // Get conversation history
  const history = sessionManager.getHistory(playerId, philosopherId);

  // Add player message to history
  sessionManager.addMessage(playerId, philosopherId, 'user', message);

  // Stream philosopher response
  let fullResponse = '';

  cliBridge
    .queryPhilosopher(systemPrompt, history, message, (chunk) => {
      fullResponse += chunk;
      res.write(`data: ${JSON.stringify({ type: 'text', text: chunk })}\n\n`);
    })
    .then(() => {
      // Save philosopher response to history
      sessionManager.addMessage(playerId, philosopherId, 'assistant', fullResponse);
      res.write(`data: ${JSON.stringify({ type: 'done', fullText: fullResponse })}\n\n`);
      res.end();
    })
    .catch((err) => {
      console.error('Dialogue error:', err.message);
      res.write(`data: ${JSON.stringify({ type: 'error', error: err.message })}\n\n`);
      res.end();
    });

  // Handle client disconnect
  req.on('close', () => {
    // Client disconnected — response already cleaned up
  });
});

/**
 * DELETE /api/dialogue/session
 * Clear a dialogue session.
 * Body: { playerId, philosopherId }
 */
router.delete('/session', (req, res) => {
  const { playerId = 'default', philosopherId } = req.body;

  if (philosopherId) {
    sessionManager.clearSession(playerId, philosopherId);
  } else {
    sessionManager.clearPlayer(playerId);
  }

  res.json({ ok: true });
});

module.exports = router;
