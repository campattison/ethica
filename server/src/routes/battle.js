const express = require('express');
const router = express.Router();
const { v4: uuidv4 } = require('uuid');
const cliBridge = require('../services/cli-bridge');
const sessionManager = require('../services/session-manager');
const battleEngine = require('../services/battle-engine');
const promptRegistry = require('../prompts/registry');
const ARGUMENT_FORMS = require('../data/argument-forms');

/**
 * POST /api/battle/start
 * Start a new battle with a philosopher.
 * Body: { playerId, philosopherId }
 */
router.post('/start', (req, res) => {
  const { playerId = 'default', philosopherId } = req.body;

  if (!philosopherId) {
    return res.status(400).json({ error: 'philosopherId required' });
  }

  // Load philosopher data (from client-side philosophers.json via request or preloaded)
  const philosopherData = req.body.philosopherData || {
    id: philosopherId,
    name: philosopherId,
    tradition: 'deontology',
    level: 1,
  };

  const battleId = uuidv4();
  const battle = battleEngine.startBattle(battleId, philosopherData);

  // Clear any previous dialogue session for clean battle context
  sessionManager.clearSession(playerId, `battle:${philosopherId}`);

  res.json({
    battleId,
    battle: {
      playerHp: battle.playerHp,
      philosopherHp: battle.philosopherHp,
      exchanges: battle.exchanges,
      maxExchanges: battle.maxExchanges,
      status: battle.status,
    },
  });
});

/**
 * POST /api/battle/move
 * SSE endpoint — philosopher responds to player's move.
 * Body: { battleId, playerId, philosopherId, moveType, argument, frameworkTradition? }
 */
router.post('/move', async (req, res) => {
  const { battleId, playerId = 'default', philosopherId, moveType, argument, frameworkTradition, beliefs, openingStatement } = req.body;

  // argument is only required for non-agree, non-toolkit moves
  if (!battleId || !philosopherId || !moveType) {
    return res.status(400).json({ error: 'battleId, philosopherId, and moveType required' });
  }
  const isToolkit = argument === '[TOOLKIT]';
  const allyMatch = argument ? argument.match(/^\[PHILOSOPHER_ALLY:([a-z0-9_-]+)\]$/i) : null;
  const isPhilosopherAlly = !!allyMatch;
  const allyPhilosopherId = allyMatch ? allyMatch[1] : null;
  if (moveType !== 'agree' && moveType !== 'reconstruct' && !argument && !isToolkit) {
    return res.status(400).json({ error: 'argument required for non-agree, non-reconstruct moves' });
  }
  if (moveType === 'reconstruct' && !argument) {
    return res.status(400).json({ error: 'reconstruction argument required for reconstruct moves' });
  }

  const battle = battleEngine.getBattle(battleId);
  if (!battle) {
    return res.status(404).json({ error: 'Battle not found' });
  }

  // --- Validate prompts before committing to SSE ---
  const systemPrompt = (moveType !== 'agree' && moveType !== 'reconstruct') ? promptRegistry.getPrompt(philosopherId) : null;
  if (moveType !== 'agree' && moveType !== 'reconstruct' && !systemPrompt) {
    return res.status(404).json({ error: `No prompt found for philosopher: ${philosopherId}` });
  }
  if (isPhilosopherAlly && !promptRegistry.getPrompt(allyPhilosopherId)) {
    return res.status(400).json({ error: `No prompt found for ally philosopher: ${allyPhilosopherId}` });
  }

  // SSE setup
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    Connection: 'keep-alive',
    'Access-Control-Allow-Origin': '*',
  });

  // --- RECONSTRUCT MOVE: special branch ---
  if (moveType === 'reconstruct') {
    // If client sent a curated opening, inject it into session history
    if (openingStatement) {
      const existingHistory = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
      if (existingHistory.length === 0) {
        sessionManager.addMessage(playerId, `battle:${philosopherId}`, 'assistant', openingStatement);
      }
    }

    // Get the philosopher's last response from session history
    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    const lastPhilosopherMsg = [...history].reverse().find(m => m.role === 'assistant');
    const lastStatement = lastPhilosopherMsg ? lastPhilosopherMsg.content : '';

    if (!lastStatement) {
      res.write(`data: ${JSON.stringify({ type: 'error', error: 'No philosopher statement to reconstruct' })}\n\n`);
      res.end();
      return;
    }

    const reconstructPrompt = promptRegistry.getReconstructJudgePrompt();

    // Send the philosopher's statement to the client
    res.write(`data: ${JSON.stringify({ type: 'philosopher_statement', statement: lastStatement })}\n\n`);
    res.write(`data: ${JSON.stringify({ type: 'judging' })}\n\n`);

    cliBridge
      .queryReconstructJudge(
        reconstructPrompt,
        lastStatement,
        argument,
        battle.philosopher.name || philosopherId
      )
      .then((judgeScores) => {
        // Send the reconstruct judge result
        res.write(`data: ${JSON.stringify({ type: 'reconstruct_result', judgeScores })}\n\n`);

        // Process in battle engine
        const result = battleEngine.processReconstructExchange(battleId, judgeScores, argument, '');

        res.write(`data: ${JSON.stringify({
          type: 'result',
          judgeScores,
          damage: result.damage,
          battle: result.battle,
          oneShot: result.oneShot,
        })}\n\n`);

        // If battle ended, include rewards
        if (result.battle.status !== 'active') {
          const reward = battleEngine.endBattle(battleId);
          res.write(`data: ${JSON.stringify({ type: 'battle_end', reward })}\n\n`);
        }

        res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
        res.end();
      })
      .catch((err) => {
        console.error('Reconstruct judge error:', err.message);
        // Fallback: assign moderate scores so the game continues
        const fallbackScores = {
          accuracy: 5, charity: 5, critique: 5,
          commentary: 'The judge could not fully evaluate this reconstruction.',
          weighted_score: 5,
        };
        res.write(`data: ${JSON.stringify({ type: 'reconstruct_result', judgeScores: fallbackScores })}\n\n`);
        const result = battleEngine.processReconstructExchange(battleId, fallbackScores, argument, '');
        res.write(`data: ${JSON.stringify({
          type: 'result', judgeScores: fallbackScores,
          damage: result.damage, battle: result.battle, oneShot: result.oneShot,
        })}\n\n`);
        if (result.battle.status !== 'active') {
          const reward = battleEngine.endBattle(battleId);
          res.write(`data: ${JSON.stringify({ type: 'battle_end', reward })}\n\n`);
        }
        res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
        res.end();
      });

    req.on('close', () => {});
    return;
  }

  // --- AGREE MOVE: special branch ---
  if (moveType === 'agree') {
    // Get the philosopher's last response from session history
    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    const lastPhilosopherMsg = [...history].reverse().find(m => m.role === 'assistant');
    const lastStatement = lastPhilosopherMsg ? lastPhilosopherMsg.content : '';

    if (!lastStatement) {
      res.write(`data: ${JSON.stringify({ type: 'error', error: 'No philosopher statement to agree with' })}\n\n`);
      res.end();
      return;
    }

    const agreePrompt = promptRegistry.getAgreeJudgePrompt();

    cliBridge
      .queryAgreeJudge(
        agreePrompt,
        lastStatement,
        battle.philosopher.name || philosopherId,
        beliefs || []
      )
      .then((agreeResult) => {
        // Send the agree analysis result
        res.write(`data: ${JSON.stringify({ type: 'agree_result', agreeResult })}\n\n`);

        // Process in battle engine
        const result = battleEngine.processAgreeExchange(battleId, agreeResult);

        res.write(`data: ${JSON.stringify({
          type: 'result',
          damage: result.damage,
          battle: result.battle,
        })}\n\n`);

        // If battle ended, include rewards
        if (result.battle.status !== 'active') {
          const reward = battleEngine.endBattle(battleId);
          res.write(`data: ${JSON.stringify({ type: 'battle_end', reward })}\n\n`);
        }

        res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
        res.end();
      })
      .catch((err) => {
        console.error('Agree judge error:', err.message);
        res.write(`data: ${JSON.stringify({ type: 'error', error: err.message })}\n\n`);
        res.end();
      });

    req.on('close', () => {});
    return;
  }

  // --- OPENING MOVE: philosopher presents position, no damage ---
  if (moveType === 'opening') {
    const openingContext = `You are beginning a philosophical debate. Present your core philosophical position clearly and compellingly. This is your opening statement — lay out what you believe and why. Keep it focused: state one central claim and your strongest reason for holding it. Keep your response under 200 words.`;

    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    let philosopherResponse = '';

    cliBridge
      .queryPhilosopher(systemPrompt + '\n\n' + openingContext, history, argument, (chunk) => {
        philosopherResponse += chunk;
        res.write(`data: ${JSON.stringify({ type: 'text', text: chunk })}\n\n`);
      })
      .then(() => {
        sessionManager.addMessage(playerId, `battle:${philosopherId}`, 'assistant', philosopherResponse);
        // No judge, no damage — just send current battle state unchanged
        res.write(`data: ${JSON.stringify({
          type: 'result',
          battle: {
            playerHp: battle.playerHp,
            philosopherHp: battle.philosopherHp,
            exchanges: battle.exchanges,
            maxExchanges: battle.maxExchanges,
            status: battle.status,
          },
        })}\n\n`);
        res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
        res.end();
      })
      .catch((err) => {
        console.error('Opening move error:', err.message);
        res.write(`data: ${JSON.stringify({ type: 'error', error: err.message })}\n\n`);
        res.end();
      });

    req.on('close', () => {});
    return;
  }

  // --- STANDARD MOVES: existing flow ---

  // If this is the first move and the client sent a curated opening statement,
  // inject it into the session history so the LLM has context
  if (openingStatement) {
    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    if (history.length === 0) {
      sessionManager.addMessage(playerId, `battle:${philosopherId}`, 'assistant', openingStatement);
    }
  }

  // Auto-generate argument if toolkit or philosopher ally
  let finalArgument = argument;
  if (isToolkit) {
    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    const lastPhilMsg = [...history].reverse().find(m => m.role === 'assistant');
    const moveNames = { counterexample: 'counterexample', reductio: 'reductio ad absurdum', socratic_questioning: 'Socratic question', framework_shift: 'framework shift' };
    const toolkitPrompt = `You are a philosophy student's toolkit. Generate a strong, concise ${moveNames[moveType] || moveType} argument against this philosopher's position. The philosopher just said: "${lastPhilMsg ? lastPhilMsg.content : 'their opening position'}". Write ONLY the argument itself in 2-3 sentences. Be philosophically rigorous.`;
    try {
      finalArgument = await cliBridge.queryClaudeRaw(toolkitPrompt, { timeout: 60000, model: 'sonnet' });
      res.write(`data: ${JSON.stringify({ type: 'toolkit_argument', argument: finalArgument })}\n\n`);
    } catch (err) {
      console.error('[Toolkit] Argument generation failed:', err.message);
      finalArgument = `Consider whether your position truly holds under scrutiny. A ${moveType} analysis reveals potential weaknesses in your reasoning.`;
      res.write(`data: ${JSON.stringify({ type: 'toolkit_argument', argument: finalArgument })}\n\n`);
    }
  } else if (isPhilosopherAlly) {
    // Generate argument in the captured ally philosopher's voice
    const allyPrompt = promptRegistry.getPrompt(allyPhilosopherId);
    const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
    const lastPhilMsg = [...history].reverse().find(m => m.role === 'assistant');
    const opponentName = battle.philosopher.name || philosopherId;
    const moveNames = {
      counterexample: 'counterexample',
      reductio: 'reductio ad absurdum',
      socratic_questioning: 'Socratic question',
      framework_shift: 'framework shift',
    };

    const allyArgumentPrompt = `${allyPrompt}

---

BATTLE CONTEXT: You have been captured by a philosophy student and now fight as their ally. You are deployed to argue against ${opponentName} on the student's behalf.

${lastPhilMsg ? `Your opponent (${opponentName}) just said:\n"${lastPhilMsg.content}"` : `You are responding to ${opponentName}'s opening position.`}

The student wants you to use a **${moveNames[moveType] || moveType}** argument. Argue in your own philosophical voice, drawing from your actual positions and works. Write ONLY the argument itself (2-4 sentences). Be rigorous and stay in character.`;

    try {
      finalArgument = await cliBridge.queryClaudeRaw(allyArgumentPrompt, { timeout: 30000 });
      if (!finalArgument || !finalArgument.trim()) {
        finalArgument = `I must challenge this position. A careful ${moveNames[moveType] || moveType} analysis reveals it fails to account for crucial philosophical considerations.`;
      }
      res.write(`data: ${JSON.stringify({ type: 'toolkit_argument', argument: finalArgument })}\n\n`);
    } catch (err) {
      console.error('[Battle] Philosopher ally generation failed:', err.message);
      finalArgument = `I must challenge this position. A careful ${moveNames[moveType] || moveType} analysis reveals it fails to account for crucial philosophical considerations.`;
      res.write(`data: ${JSON.stringify({ type: 'toolkit_argument', argument: finalArgument })}\n\n`);
    }
  }

  // Build battle context
  const allyDisplayName = allyPhilosopherId
    ? allyPhilosopherId.charAt(0).toUpperCase() + allyPhilosopherId.slice(1)
    : null;
  const battleContext = isPhilosopherAlly
    ? `You are in a philosophical debate battle. The student has deployed their captured ally, ${allyDisplayName}, to argue against you. ${allyDisplayName} has used a "${moveType}" move.
${allyDisplayName}'s argument: "${finalArgument}"

Respond in character. You are now debating a fellow philosopher, not just a student — match their level. Defend your position rigorously.
${battle.shouldSignatureMove ? '\n[USE YOUR SIGNATURE MOVE — your conviction is being challenged at its core. Deploy your most powerful philosophical argument.]' : ''}
Keep your response under 300 words.`
    : `You are in a philosophical debate battle. The student has used the move type "${moveType}".
Their argument: "${finalArgument}"

Respond in character. Defend your philosophical position. Be rigorous but educational.
${battle.shouldSignatureMove ? '\n[USE YOUR SIGNATURE MOVE — your conviction is being challenged at its core. Deploy your most powerful philosophical argument.]' : ''}
Keep your response under 300 words.`;

  // Capture philosopher's PREVIOUS statement (what the player is responding to)
  const historyBeforeMove = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
  const lastPhilosopherStatement = [...historyBeforeMove].reverse().find(m => m.role === 'assistant');
  const philosopherPrevStatement = lastPhilosopherStatement ? lastPhilosopherStatement.content : '';

  const history = sessionManager.getHistory(playerId, `battle:${philosopherId}`);
  sessionManager.addMessage(playerId, `battle:${philosopherId}`, 'user', `[${moveType}] ${finalArgument}`);

  const isFirstExchange = battle.exchanges === 0;
  const philName = battle.philosopher.name || philosopherId;

  // Collect previous commentary for anti-repetition
  const previousPlayerCommentary = battle.scores
    .map(s => s.playerCommentary || s.commentary)
    .filter(Boolean);
  const previousCounterCommentary = battle.scores
    .map(s => s.counterCommentary)
    .filter(Boolean);

  // ===== PHASE 1: Player judge (runs BEFORE philosopher responds) =====
  // The player judge only needs the philosopher's previous statement + player's argument
  res.write(`data: ${JSON.stringify({ type: 'judging', phase: 'player' })}\n\n`);

  let playerJudgeScores;
  try {
    playerJudgeScores = await cliBridge.queryJudge(
      promptRegistry.getJudgePrompt(),
      philosopherPrevStatement,
      finalArgument,
      moveType,
      philName,
      previousPlayerCommentary
    );
  } catch (err) {
    console.error('[Player Judge Error]', err.message);
    playerJudgeScores = {
      logical_validity: 5, engagement: 5, philosophical_precision: 5,
      rhetorical_clarity: 5, originality: 5, dialectical_awareness: 5,
      commentary: `[Judge error: ${err.message.slice(0, 120)}]`,
      philosopher_reaction: 'The philosopher considers your words carefully.',
    };
  }

  // Apply player's damage to philosopher (Phase 1 of engine)
  const playerResult = battleEngine.applyPlayerAttack(
    battleId, playerJudgeScores, moveType, finalArgument, frameworkTradition
  );

  // Send player judge result — client animates philosopher HP drop
  res.write(`data: ${JSON.stringify({
    type: 'player_judge_result',
    judgeScores: playerJudgeScores,
    damage: playerResult.damage,
    battle: playerResult.battle,
  })}\n\n`);

  // ===== PHASE 2: Philosopher responds (streamed) =====
  let philosopherResponse = '';

  cliBridge
    .queryPhilosopher(systemPrompt + '\n\n' + battleContext, history, finalArgument, (chunk) => {
      philosopherResponse += chunk;
      res.write(`data: ${JSON.stringify({ type: 'text', text: chunk })}\n\n`);
    })
    .then(async () => {
      sessionManager.addMessage(playerId, `battle:${philosopherId}`, 'assistant', philosopherResponse);

      // ===== PHASE 3: Counter judge (philosopher's retaliation) =====
      let counterJudgeScores = null;

      if (!isFirstExchange) {
        res.write(`data: ${JSON.stringify({ type: 'judging', phase: 'counter' })}\n\n`);

        try {
          counterJudgeScores = await cliBridge.queryCounterJudge(
            promptRegistry.getCounterJudgePrompt(),
            finalArgument,
            philosopherResponse,
            philName,
            previousCounterCommentary
          );
        } catch (err) {
          console.error('[Counter Judge Error]', err.message);
          counterJudgeScores = {
            logical_validity: 5, engagement: 5, philosophical_precision: 5,
            rhetorical_clarity: 5, originality: 5, dialectical_awareness: 5,
            commentary: `[Counter judge error: ${err.message.slice(0, 100)}]`,
          };
        }
      }

      // Finalize exchange (Phase 2 of engine — philosopher counter damage + win/lose)
      const counterResult = battleEngine.applyPhilosopherCounter(
        battleId, counterJudgeScores, philosopherResponse
      );

      // Send counter judge result — client animates player HP drop (if any)
      if (!isFirstExchange && counterJudgeScores) {
        res.write(`data: ${JSON.stringify({
          type: 'counter_judge_result',
          counterJudgeScores,
          damage: counterResult.damage,
          battle: counterResult.battle,
        })}\n\n`);
      }

      // Send final result — battle state, combos, signature moves
      res.write(`data: ${JSON.stringify({
        type: 'result',
        battle: counterResult.battle,
        combo: counterResult.combo,
        shouldSignatureMove: counterResult.shouldSignatureMove,
      })}\n\n`);

      // If battle ended, include rewards
      if (counterResult.battle.status !== 'active') {
        const reward = battleEngine.endBattle(battleId);
        res.write(`data: ${JSON.stringify({ type: 'battle_end', reward })}\n\n`);
      }

      // Suggest moves for next round
      if (counterResult.battle.status === 'active' && philosopherResponse) {
        try {
          const suggesterPrompt = promptRegistry.getMoveSuggesterPrompt();
          if (suggesterPrompt) {
            const suggestions = await cliBridge.querySuggestMoves(
              suggesterPrompt, ARGUMENT_FORMS, philosopherResponse
            );
            res.write(`data: ${JSON.stringify({ type: 'move_suggestions', suggestions })}\n\n`);
          }
        } catch (suggestErr) {
          console.warn('Move suggestion failed (non-fatal):', suggestErr.message);
        }
      }

      res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
      res.end();
    })
    .catch((err) => {
      console.error('Battle move error:', err.message);
      // Still finalize the exchange with no counter damage so state doesn't get stuck
      battleEngine.applyPhilosopherCounter(battleId, null, '');
      res.write(`data: ${JSON.stringify({ type: 'error', error: err.message })}\n\n`);
      res.end();
    });

  req.on('close', () => {});
});

/**
 * GET /api/battle/:battleId
 * Get current battle state.
 */
router.get('/:battleId', (req, res) => {
  const battle = battleEngine.getBattle(req.params.battleId);
  if (!battle) {
    return res.status(404).json({ error: 'Battle not found' });
  }
  res.json({
    playerHp: battle.playerHp,
    philosopherHp: battle.philosopherHp,
    exchanges: battle.exchanges,
    maxExchanges: battle.maxExchanges,
    status: battle.status,
    scores: battle.scores,
  });
});

module.exports = router;
