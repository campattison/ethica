const fs = require('fs');
const path = require('path');

/**
 * Prompt Registry — loads and manages 37 philosopher system prompts
 * and the battle judge prompt.
 */

class PromptRegistry {
  constructor() {
    this.prompts = new Map();
    this.judgePrompt = '';
    this.agreeJudgePrompt = '';
    this.reconstructJudgePrompt = '';
    this.loaded = false;
  }

  /**
   * Load all philosopher prompts from the philosophers/ directory
   * and the battle judge prompt.
   */
  load() {
    const promptDir = path.join(__dirname, 'philosophers');

    if (!fs.existsSync(promptDir)) {
      console.warn(`Prompt directory not found: ${promptDir}`);
      this.loaded = true;
      return;
    }

    const files = fs.readdirSync(promptDir).filter(f => f.endsWith('.md'));
    for (const file of files) {
      const id = path.basename(file, '.md');
      const content = fs.readFileSync(path.join(promptDir, file), 'utf-8');
      this.prompts.set(id, content);
    }

    // Load judge prompt
    const judgePath = path.join(__dirname, 'battle-judge.md');
    if (fs.existsSync(judgePath)) {
      this.judgePrompt = fs.readFileSync(judgePath, 'utf-8');
    }

    // Load agree judge prompt
    const agreeJudgePath = path.join(__dirname, 'agree-judge.md');
    if (fs.existsSync(agreeJudgePath)) {
      this.agreeJudgePrompt = fs.readFileSync(agreeJudgePath, 'utf-8');
    }

    // Load reconstruct judge prompt
    const reconstructJudgePath = path.join(__dirname, 'reconstruct-judge.md');
    if (fs.existsSync(reconstructJudgePath)) {
      this.reconstructJudgePrompt = fs.readFileSync(reconstructJudgePath, 'utf-8');
    }

    this.loaded = true;
    console.log(`Loaded ${this.prompts.size} philosopher prompts`);
  }

  /**
   * Get system prompt for a philosopher by ID.
   */
  getPrompt(philosopherId) {
    return this.prompts.get(philosopherId) || null;
  }

  /**
   * Get the battle judge prompt.
   */
  getJudgePrompt() {
    return this.judgePrompt;
  }

  /**
   * Get the agree judge prompt.
   */
  getAgreeJudgePrompt() {
    return this.agreeJudgePrompt;
  }

  /**
   * Get the reconstruct judge prompt.
   */
  getReconstructJudgePrompt() {
    return this.reconstructJudgePrompt;
  }

  /**
   * List all loaded philosopher IDs.
   */
  listPhilosophers() {
    return Array.from(this.prompts.keys());
  }
}

module.exports = new PromptRegistry();
