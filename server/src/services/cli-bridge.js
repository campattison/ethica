const { spawn } = require('child_process');
const path = require('path');

/**
 * CLI Bridge — spawns `claude -p` subprocesses and relays output.
 * Uses Max subscription via CLI, zero marginal API cost.
 */

// Resolve claude binary path — ensure it's findable from Node spawn
const CLAUDE_BIN = process.env.CLAUDE_BIN || 'claude';
const MAX_CONCURRENT = 3;
let activeProcesses = 0;
const queue = [];

function processQueue() {
  while (queue.length > 0 && activeProcesses < MAX_CONCURRENT) {
    const next = queue.shift();
    next();
  }
}

/**
 * Query Claude via CLI subprocess.
 * @param {string} prompt - The full prompt (system + history + user message)
 * @param {object} options
 * @param {boolean} [options.json=false] - Request JSON output
 * @param {function} [options.onData] - Called with each chunk of streamed output
 * @param {number} [options.timeout=30000] - Timeout in ms
 * @returns {Promise<string>} - The full response text
 */
function queryClaudeRaw(prompt, options = {}) {
  const { json = false, onData, timeout = 30000 } = options;

  return new Promise((resolve, reject) => {
    const execute = () => {
      activeProcesses++;

      const args = ['-p', prompt, '--model', 'opus'];
      if (json) {
        args.push('--output-format', 'json');
      }

      // Ensure PATH includes common locations for claude binary
      const env = { ...process.env };
      const extraPaths = [
        path.join(process.env.HOME || '', '.local/bin'),
        '/usr/local/bin',
        '/opt/homebrew/bin',
      ];
      env.PATH = [...extraPaths, env.PATH].join(':');

      const proc = spawn(CLAUDE_BIN, args, {
        env,
        stdio: ['pipe', 'pipe', 'pipe'],
      });

      // Close stdin immediately — claude -p doesn't read from stdin
      proc.stdin.end();

      let stdout = '';
      let stderr = '';
      let timedOut = false;

      const timer = setTimeout(() => {
        timedOut = true;
        proc.kill('SIGTERM');
        activeProcesses--;
        processQueue();
        reject(new Error(`CLI subprocess timed out after ${timeout}ms`));
      }, timeout);

      proc.stdout.on('data', (chunk) => {
        const text = chunk.toString();
        stdout += text;
        if (onData) onData(text);
      });

      proc.stderr.on('data', (chunk) => {
        stderr += chunk.toString();
      });

      proc.on('close', (code) => {
        if (timedOut) return;
        clearTimeout(timer);
        activeProcesses--;
        processQueue();

        if (code !== 0) {
          reject(new Error(`CLI exited with code ${code}: ${stderr}`));
        } else {
          resolve(stdout.trim());
        }
      });

      proc.on('error', (err) => {
        if (timedOut) return;
        clearTimeout(timer);
        activeProcesses--;
        processQueue();
        reject(err);
      });
    };

    if (activeProcesses >= MAX_CONCURRENT) {
      queue.push(execute);
    } else {
      execute();
    }
  });
}

/**
 * Build a full prompt from system prompt, conversation history, and user message.
 */
function buildPrompt(systemPrompt, conversationHistory, userMessage) {
  let prompt = `<system>\n${systemPrompt}\n</system>\n\n`;

  for (const msg of conversationHistory) {
    const role = msg.role === 'user' ? 'Human' : 'Philosopher';
    prompt += `${role}: ${msg.content}\n\n`;
  }

  prompt += `Human: ${userMessage}`;
  return prompt;
}

/**
 * Query a philosopher NPC for dialogue.
 * Streams output via onData callback for SSE relay.
 */
function queryPhilosopher(systemPrompt, conversationHistory, playerMessage, onData) {
  const prompt = buildPrompt(systemPrompt, conversationHistory, playerMessage);
  return queryClaudeRaw(prompt, { onData, timeout: 30000 });
}

/**
 * Query the battle judge for scoring.
 * Returns structured JSON with scores.
 */
async function queryJudge(judgePrompt, philosopherArg, playerArg, moveType, philosopherName) {
  const prompt = `${judgePrompt}

PHILOSOPHER: ${philosopherName}
PHILOSOPHER'S ARGUMENT: ${philosopherArg}
PLAYER'S MOVE TYPE: ${moveType}
PLAYER'S ARGUMENT: ${playerArg}

Evaluate the player's argument and return a JSON object with these exact fields:
{
  "logical_validity": <0-10>,
  "engagement": <0-10>,
  "philosophical_precision": <0-10>,
  "rhetorical_clarity": <0-10>,
  "originality": <0-10>,
  "dialectical_awareness": <0-10>,
  "commentary": "<brief judge commentary on the argument's strengths and weaknesses>",
  "philosopher_reaction": "<how the philosopher would react to this argument>"
}`;

  const response = await queryClaudeRaw(prompt, { timeout: 30000 });

  // Parse JSON from response — handle markdown code fences
  let jsonStr = response;
  const fenceMatch = response.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (fenceMatch) {
    jsonStr = fenceMatch[1];
  }

  try {
    return JSON.parse(jsonStr.trim());
  } catch (e) {
    // Try to find a JSON object in the response
    const objMatch = response.match(/\{[\s\S]*\}/);
    if (objMatch) {
      return JSON.parse(objMatch[0]);
    }
    throw new Error(`Failed to parse judge response as JSON: ${response.slice(0, 200)}`);
  }
}

/**
 * Query the agree judge for belief consistency checking.
 * Returns structured JSON with contradiction analysis.
 */
async function queryAgreeJudge(agreePrompt, philosopherStatement, philosopherName, beliefs) {
  const beliefList = beliefs && beliefs.length > 0
    ? beliefs.map((b, i) => `${i + 1}. [${b.philosopherId}] (${b.topic}): "${b.claim}"`).join('\n')
    : '(No existing beliefs)';

  const prompt = `${agreePrompt}

PHILOSOPHER: ${philosopherName}
PHILOSOPHER'S STATEMENT: ${philosopherStatement}

STUDENT'S EXISTING BELIEFS:
${beliefList}

Evaluate whether agreeing with this philosopher's claim contradicts any existing beliefs. Return a JSON object.`;

  const response = await queryClaudeRaw(prompt, { timeout: 30000 });

  // Parse JSON from response — handle markdown code fences
  let jsonStr = response;
  const fenceMatch = response.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (fenceMatch) {
    jsonStr = fenceMatch[1];
  }

  try {
    return JSON.parse(jsonStr.trim());
  } catch (e) {
    // Try to find a JSON object in the response
    const objMatch = response.match(/\{[\s\S]*\}/);
    if (objMatch) {
      return JSON.parse(objMatch[0]);
    }
    throw new Error(`Failed to parse agree judge response as JSON: ${response.slice(0, 200)}`);
  }
}

/**
 * Query the reconstruct judge for reconstruction evaluation.
 * Returns structured JSON with accuracy, charity, critique scores.
 */
async function queryReconstructJudge(reconstructPrompt, philosopherStatement, playerReconstruction, philosopherName) {
  const prompt = `${reconstructPrompt}

PHILOSOPHER: ${philosopherName}
PHILOSOPHER'S STATEMENT: ${philosopherStatement}

PLAYER'S RECONSTRUCTION AND CRITIQUE: ${playerReconstruction}

Evaluate the player's reconstruction and return a JSON object.`;

  const response = await queryClaudeRaw(prompt, { timeout: 30000 });

  // Parse JSON from response — handle markdown code fences
  let jsonStr = response;
  const fenceMatch = response.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (fenceMatch) {
    jsonStr = fenceMatch[1];
  }

  try {
    return JSON.parse(jsonStr.trim());
  } catch (e) {
    // Try to find a JSON object in the response
    const objMatch = response.match(/\{[\s\S]*\}/);
    if (objMatch) {
      return JSON.parse(objMatch[0]);
    }
    throw new Error(`Failed to parse reconstruct judge response as JSON: ${response.slice(0, 200)}`);
  }
}

function getStatus() {
  return {
    activeProcesses,
    queueLength: queue.length,
    maxConcurrent: MAX_CONCURRENT,
  };
}

module.exports = {
  queryClaudeRaw,
  queryPhilosopher,
  queryJudge,
  queryAgreeJudge,
  queryReconstructJudge,
  buildPrompt,
  getStatus,
};
