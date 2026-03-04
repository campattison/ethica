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
    this.counterJudgePrompt = '';
    this.agreeJudgePrompt = '';
    this.reconstructJudgePrompt = '';
    this.quizRecallJudgePrompt = '';
    this.quizObjectionJudgePrompt = '';
    this.quizReconstructJudgePrompt = '';
    this.quizDistinguishJudgePrompt = '';
    this.quizApplyJudgePrompt = '';
    this.moveSuggesterPrompt = '';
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

    // Load counter judge prompt (evaluates philosopher's response)
    const counterJudgePath = path.join(__dirname, 'battle-judge-counter.md');
    if (fs.existsSync(counterJudgePath)) {
      this.counterJudgePrompt = fs.readFileSync(counterJudgePath, 'utf-8');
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

    // Load quiz recall judge prompt
    const quizRecallJudgePath = path.join(__dirname, 'quiz-recall-judge.md');
    if (fs.existsSync(quizRecallJudgePath)) {
      this.quizRecallJudgePrompt = fs.readFileSync(quizRecallJudgePath, 'utf-8');
    }

    // Load quiz challenge judge prompts
    const quizJudgePrompts = [
      ['quiz-objection-judge.md', 'quizObjectionJudgePrompt'],
      ['quiz-reconstruct-judge.md', 'quizReconstructJudgePrompt'],
      ['quiz-distinguish-judge.md', 'quizDistinguishJudgePrompt'],
      ['quiz-apply-judge.md', 'quizApplyJudgePrompt'],
    ];
    for (const [file, prop] of quizJudgePrompts) {
      const p = path.join(__dirname, file);
      if (fs.existsSync(p)) {
        this[prop] = fs.readFileSync(p, 'utf-8');
      }
    }

    // Load move suggester prompt
    const moveSuggesterPath = path.join(__dirname, 'move-suggester.md');
    if (fs.existsSync(moveSuggesterPath)) {
      this.moveSuggesterPrompt = fs.readFileSync(moveSuggesterPath, 'utf-8');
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
   * Get the counter judge prompt (evaluates philosopher's response).
   */
  getCounterJudgePrompt() {
    return this.counterJudgePrompt;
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
   * Get the quiz recall judge prompt.
   */
  getQuizRecallJudgePrompt() {
    return this.quizRecallJudgePrompt;
  }

  getQuizObjectionJudgePrompt() {
    return this.quizObjectionJudgePrompt;
  }

  getQuizReconstructJudgePrompt() {
    return this.quizReconstructJudgePrompt;
  }

  getQuizDistinguishJudgePrompt() {
    return this.quizDistinguishJudgePrompt;
  }

  getQuizApplyJudgePrompt() {
    return this.quizApplyJudgePrompt;
  }

  /**
   * Get the move suggester prompt.
   */
  getMoveSuggesterPrompt() {
    return this.moveSuggesterPrompt;
  }

  /**
   * Get a quiz challenge judge prompt by challenge type.
   * @param {string} challengeType - One of: objection, reconstruct, distinguish, apply, recall
   * @returns {string|null}
   */
  getQuizJudgePrompt(challengeType) {
    const map = {
      objection: this.quizObjectionJudgePrompt,
      reconstruct: this.quizReconstructJudgePrompt,
      distinguish: this.quizDistinguishJudgePrompt,
      apply: this.quizApplyJudgePrompt,
      recall: this.quizRecallJudgePrompt,
    };
    return map[challengeType] || null;
  }

  /**
   * List all loaded philosopher IDs.
   */
  listPhilosophers() {
    return Array.from(this.prompts.keys());
  }
}

module.exports = new PromptRegistry();
