/**
 * API Client — communicates with the Express backend.
 * Handles SSE streaming for dialogue and battle, JSON for status/control.
 */

const API_BASE = window.ETHICA_API_BASE || 'http://localhost:3000';

/**
 * Start a dialogue SSE stream with a philosopher.
 * @param {string} philosopherId
 * @param {string} message
 * @param {object} callbacks
 * @param {function} callbacks.onText - Called with each text chunk
 * @param {function} callbacks.onDone - Called when response is complete
 * @param {function} callbacks.onError - Called on error
 * @param {string} [playerId='default']
 */
export function streamDialogue(philosopherId, message, callbacks, playerId = 'default') {
  const { onText, onDone, onError } = callbacks;

  fetch(`${API_BASE}/api/dialogue`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ playerId, philosopherId, message }),
  })
    .then((response) => {
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      function read() {
        reader.read().then(({ done, value }) => {
          if (done) {
            onDone();
            return;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop(); // Keep incomplete line in buffer

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6));
                if (data.type === 'text') {
                  onText(data.text);
                } else if (data.type === 'done') {
                  onDone(data.fullText);
                  return;
                } else if (data.type === 'error') {
                  onError(data.error);
                  return;
                }
              } catch (e) {
                // Skip malformed JSON
              }
            }
          }
          read();
        });
      }

      read();
    })
    .catch((err) => {
      onError(err.message);
    });
}

/**
 * Start a battle with a philosopher.
 * @param {string} philosopherId
 * @param {object} philosopherData - Game data for the philosopher
 * @param {string} [playerId='default']
 * @returns {Promise<{battleId: string, battle: object}>}
 */
export async function startBattle(philosopherId, philosopherData, playerId = 'default') {
  const res = await fetch(`${API_BASE}/api/battle/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ playerId, philosopherId, philosopherData }),
  });
  return res.json();
}

/**
 * Submit a battle move and stream the philosopher's response + judge evaluation.
 * @param {object} params
 * @param {string} params.battleId
 * @param {string} params.philosopherId
 * @param {string} params.moveType
 * @param {string} [params.argument]
 * @param {string} [params.frameworkTradition]
 * @param {Array} [params.beliefs] - Player's current beliefs (for agree moves)
 * @param {string} [params.openingStatement] - Curated opening text (for first move context threading)
 * @param {string} [params.playerId='default']
 * @param {object} callbacks
 * @param {function} callbacks.onText - Philosopher response text chunks
 * @param {function} callbacks.onJudging - Judge is evaluating (phase: 'player' or 'counter')
 * @param {function} [callbacks.onPlayerJudgeResult] - Player's attack judged — philosopher takes damage
 * @param {function} [callbacks.onCounterJudgeResult] - Philosopher's counter judged — player takes damage
 * @param {function} callbacks.onResult - Final battle state + combo + signature
 * @param {function} [callbacks.onAgreeResult] - Agree move result (claim, contradiction, etc.)
 * @param {function} [callbacks.onToolkitArgument] - Auto-generated toolkit argument
 * @param {function} callbacks.onBattleEnd - Battle ended with reward
 * @param {function} callbacks.onDone - All processing complete
 * @param {function} callbacks.onError - Error occurred
 */
export function streamBattleMove(params, callbacks) {
  const { battleId, philosopherId, moveType, argument, frameworkTradition, beliefs, openingStatement, playerId = 'default' } = params;
  const { onText, onJudging, onPlayerJudgeResult, onCounterJudgeResult, onResult, onAgreeResult, onReconstructResult, onPhilosopherStatement, onToolkitArgument, onMoveSuggestions, onBattleEnd, onDone, onError } = callbacks;

  fetch(`${API_BASE}/api/battle/move`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ battleId, playerId, philosopherId, moveType, argument, frameworkTradition, beliefs, openingStatement }),
  })
    .then((response) => {
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      function read() {
        reader.read().then(({ done, value }) => {
          if (done) {
            onDone();
            return;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop();

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6));
                switch (data.type) {
                  case 'text':
                    onText(data.text);
                    break;
                  case 'judging':
                    onJudging(data.phase);
                    break;
                  case 'player_judge_result':
                    if (onPlayerJudgeResult) onPlayerJudgeResult(data);
                    break;
                  case 'counter_judge_result':
                    if (onCounterJudgeResult) onCounterJudgeResult(data);
                    break;
                  case 'agree_result':
                    if (onAgreeResult) onAgreeResult(data);
                    break;
                  case 'reconstruct_result':
                    if (onReconstructResult) onReconstructResult(data);
                    break;
                  case 'philosopher_statement':
                    if (onPhilosopherStatement) onPhilosopherStatement(data.statement);
                    break;
                  case 'toolkit_argument':
                    if (onToolkitArgument) onToolkitArgument(data.argument);
                    break;
                  case 'move_suggestions':
                    if (onMoveSuggestions) onMoveSuggestions(data.suggestions);
                    break;
                  case 'result':
                    onResult(data);
                    break;
                  case 'battle_end':
                    onBattleEnd(data.reward);
                    break;
                  case 'done':
                    onDone();
                    return;
                  case 'error':
                    onError(data.error);
                    return;
                }
              } catch (e) {
                // Skip malformed JSON
              }
            }
          }
          read();
        });
      }

      read();
    })
    .catch((err) => {
      onError(err.message);
    });
}

/**
 * Get battle state.
 * @param {string} battleId
 * @returns {Promise<object>}
 */
export async function getBattleState(battleId) {
  const res = await fetch(`${API_BASE}/api/battle/${battleId}`);
  return res.json();
}

/**
 * Get server status.
 * @returns {Promise<object>}
 */
export async function getStatus() {
  const res = await fetch(`${API_BASE}/api/status`);
  return res.json();
}

/**
 * Clear a dialogue session.
 * @param {string} philosopherId
 * @param {string} [playerId='default']
 */
export async function clearSession(philosopherId, playerId = 'default') {
  await fetch(`${API_BASE}/api/dialogue/session`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ playerId, philosopherId }),
  });
}

/**
 * Evaluate a free-text quiz challenge via LLM judge.
 * @param {object} payload
 * @param {string} payload.challenge_type - One of: objection, reconstruct, distinguish, apply
 * @param {string} payload.studentAnswer
 * @param {object} payload... - Additional fields depending on challenge_type
 * @returns {Promise<{score: number, dimensions: object, commentary: string, feedback: string}>}
 */
export async function evaluateChallenge(payload) {
  const res = await fetch(`${API_BASE}/api/quiz/evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return res.json();
}

/**
 * Evaluate a recall-mode quiz answer via LLM judge.
 * @param {object} params
 * @param {string} params.philosopherName
 * @param {string} params.tradition
 * @param {string} params.coreAssumptions
 * @param {string} params.studentAnswer
 * @returns {Promise<{accuracy: number, specificity: number, completeness: number, weighted_score: number, feedback: string}>}
 */
export async function evaluateRecall({ philosopherName, tradition, coreAssumptions, studentAnswer }) {
  const res = await fetch(`${API_BASE}/api/quiz/evaluate-recall`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ philosopherName, tradition, coreAssumptions, studentAnswer }),
  });
  return res.json();
}
