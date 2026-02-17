const express = require('express');
const router = express.Router();
const cliBridge = require('../services/cli-bridge');
const promptRegistry = require('../prompts/registry');

/**
 * POST /api/quiz/evaluate-recall
 * Evaluate a student's recall answer using LLM judge.
 * Body: { philosopherName, tradition, coreAssumptions, studentAnswer }
 * Returns: { accuracy, specificity, completeness, weighted_score, feedback }
 */
router.post('/evaluate-recall', async (req, res) => {
  const { philosopherName, tradition, coreAssumptions, studentAnswer } = req.body;

  if (!philosopherName || !studentAnswer) {
    return res.status(400).json({ error: 'philosopherName and studentAnswer required' });
  }

  try {
    let prompt = promptRegistry.getQuizRecallJudgePrompt();
    prompt = prompt
      .replace('{{PHILOSOPHER_NAME}}', philosopherName)
      .replace('{{TRADITION}}', tradition || 'unknown')
      .replace('{{CORE_ASSUMPTIONS}}', coreAssumptions || 'Not provided')
      .replace('{{STUDENT_ANSWER}}', studentAnswer);

    const response = await cliBridge.queryClaudeRaw(prompt, { timeout: 15000 });

    // Parse JSON from response
    let result;
    try {
      // Strip markdown fencing if present
      const cleaned = response.replace(/```json\n?/g, '').replace(/```\n?/g, '').trim();
      result = JSON.parse(cleaned);
    } catch (parseErr) {
      // Fallback: try to extract JSON from response
      const jsonMatch = response.match(/\{[\s\S]*\}/);
      if (jsonMatch) {
        result = JSON.parse(jsonMatch[0]);
      } else {
        throw new Error('Could not parse judge response as JSON');
      }
    }

    // Ensure weighted_score is calculated
    if (!result.weighted_score) {
      result.weighted_score =
        (result.accuracy || 0) * 0.5 +
        (result.specificity || 0) * 0.3 +
        (result.completeness || 0) * 0.2;
    }

    res.json(result);
  } catch (err) {
    console.error('[quiz/evaluate-recall] Error:', err.message);
    res.status(500).json({
      error: 'Failed to evaluate recall',
      // Provide a fallback score so the game doesn't break
      accuracy: 5,
      specificity: 5,
      completeness: 5,
      weighted_score: 5,
      feedback: 'Could not evaluate — grading generously.',
    });
  }
});

/**
 * POST /api/quiz/evaluate
 * Generalized evaluation endpoint for all free-text quiz challenge types.
 * Body: { challenge_type, ...fields }
 *   - objection: { philosopherName, tradition, claim, studentAnswer }
 *   - reconstruct: { philosopherName, tradition, coreAssumptions, keyWorks, studentAnswer }
 *   - distinguish: { philosopherAName, philosopherBName, tradition, philosopherAPosition, philosopherBPosition, studentAnswer }
 *   - apply: { philosopherAName, traditionA, quote, philosopherBName, traditionB, philosopherBPosition, studentAnswer }
 * Returns: { score, dimensions, commentary }
 */
router.post('/evaluate', async (req, res) => {
  const { challenge_type, studentAnswer } = req.body;

  if (!challenge_type || !studentAnswer) {
    return res.status(400).json({ error: 'challenge_type and studentAnswer required' });
  }

  const prompt = promptRegistry.getQuizJudgePrompt(challenge_type);
  if (!prompt) {
    return res.status(400).json({ error: `Unknown challenge_type: ${challenge_type}` });
  }

  try {
    // Build substitution map from all provided fields
    const substitutions = {
      '{{PHILOSOPHER_NAME}}': req.body.philosopherName || '',
      '{{TRADITION}}': req.body.tradition || '',
      '{{CLAIM}}': req.body.claim || '',
      '{{CORE_ASSUMPTIONS}}': req.body.coreAssumptions || '',
      '{{KEY_WORKS}}': req.body.keyWorks || '',
      '{{STUDENT_ANSWER}}': studentAnswer,
      '{{PHILOSOPHER_A_NAME}}': req.body.philosopherAName || '',
      '{{PHILOSOPHER_B_NAME}}': req.body.philosopherBName || '',
      '{{PHILOSOPHER_A_POSITION}}': req.body.philosopherAPosition || '',
      '{{PHILOSOPHER_B_POSITION}}': req.body.philosopherBPosition || '',
      '{{TRADITION_A}}': req.body.traditionA || '',
      '{{TRADITION_B}}': req.body.traditionB || '',
      '{{QUOTE}}': req.body.quote || '',
    };

    let filledPrompt = prompt;
    for (const [key, value] of Object.entries(substitutions)) {
      filledPrompt = filledPrompt.replaceAll(key, value);
    }

    const response = await cliBridge.queryClaudeRaw(filledPrompt, { timeout: 15000 });

    // Parse JSON from response
    let result;
    try {
      const cleaned = response.replace(/```json\n?/g, '').replace(/```\n?/g, '').trim();
      result = JSON.parse(cleaned);
    } catch (parseErr) {
      const jsonMatch = response.match(/\{[\s\S]*\}/);
      if (jsonMatch) {
        result = JSON.parse(jsonMatch[0]);
      } else {
        throw new Error('Could not parse judge response as JSON');
      }
    }

    // Ensure weighted_score exists
    if (!result.weighted_score && result.weighted_score !== 0) {
      // Calculate from whatever dimensions are present
      const dims = Object.entries(result).filter(([k, v]) => typeof v === 'number' && k !== 'weighted_score');
      if (dims.length > 0) {
        result.weighted_score = dims.reduce((sum, [, v]) => sum + v, 0) / dims.length;
      } else {
        result.weighted_score = 5;
      }
    }

    res.json({
      score: result.weighted_score,
      dimensions: Object.fromEntries(
        Object.entries(result).filter(([k]) => !['weighted_score', 'feedback', 'commentary'].includes(k))
      ),
      commentary: result.commentary || result.feedback || '',
      feedback: result.feedback || '',
    });
  } catch (err) {
    console.error(`[quiz/evaluate] Error (${challenge_type}):`, err.message);
    res.status(500).json({
      error: 'Failed to evaluate challenge',
      score: 5,
      dimensions: {},
      commentary: 'Could not evaluate — grading generously.',
      feedback: 'Could not evaluate — grading generously.',
    });
  }
});

module.exports = router;
