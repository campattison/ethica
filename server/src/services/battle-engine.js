/**
 * Battle Engine — manages battle state, damage calculation, and type effectiveness.
 */

const SCORE_WEIGHTS = {
  logical_validity: 0.25,
  engagement: 0.25,
  philosophical_precision: 0.20,
  rhetorical_clarity: 0.15,
  originality: 0.10,
  dialectical_awareness: 0.05,
};

const TYPE_CHART = {
  virtue_ethics:      { strong: 'consequentialism', weak: 'metaethics' },
  deontology:         { strong: 'social_contract',  weak: 'consequentialism' },
  consequentialism:   { strong: 'deontology',       weak: 'virtue_ethics' },
  social_contract:    { strong: 'moral_psychology',  weak: 'deontology' },
  metaethics:         { strong: 'virtue_ethics',     weak: 'applied_ethics' },
  moral_psychology:   { strong: 'metaethics',        weak: 'social_contract' },
  applied_ethics:     { strong: 'moral_psychology',  weak: 'metaethics' },
};

const MOVE_BONUSES = {
  counterexample:      { bonus_dim: 'engagement', bonus: 2, risk_dim: 'logical_validity', risk: -2 },
  reductio:            { bonus_dim: 'logical_validity', bonus: 2, risk_dim: 'engagement', risk: -3 },
  socratic_questioning: { bonus_dim: 'dialectical_awareness', bonus: 2, damage_mult: 0.7, debuff: true },
  framework_shift:     { bonus_dim: 'originality', bonus: 2, risk_dim: 'engagement', risk: -2, type_check: true },
  free_form:           { bonus_dim: null, bonus: 0, risk_dim: null, risk: 0 },
};

const DEFAULT_PLAYER_HP = 100;
const DEFAULT_PHILOSOPHER_HP = 100;
const MAX_EXCHANGES = 5;
const SIGNATURE_MOVE_THRESHOLD = 0.3; // 30% HP

class BattleEngine {
  constructor() {
    /** @type {Map<string, BattleState>} */
    this.battles = new Map();
  }

  /**
   * Start a new battle.
   */
  startBattle(battleId, philosopherData) {
    const role = philosopherData.role || '';
    const maxExchanges = role === 'goon' ? 3 : MAX_EXCHANGES;
    const state = {
      id: battleId,
      philosopher: philosopherData,
      playerHp: DEFAULT_PLAYER_HP,
      philosopherHp: DEFAULT_PHILOSOPHER_HP,
      exchanges: 0,
      maxExchanges,
      playerMoves: [],
      philosopherMoves: [],
      scores: [],
      status: 'active', // active, player_win, philosopher_win, draw
      signatureMoveUsed: false,
      comboTracker: [],
    };
    this.battles.set(battleId, state);
    return state;
  }

  /**
   * Get battle state.
   */
  getBattle(battleId) {
    return this.battles.get(battleId);
  }

  /**
   * Calculate weighted score from judge dimensions.
   */
  calculateWeightedScore(scores) {
    let total = 0;
    for (const [dim, weight] of Object.entries(SCORE_WEIGHTS)) {
      total += (scores[dim] || 0) * weight;
    }
    return total;
  }

  /**
   * Apply move bonuses/risks to scores.
   */
  applyMoveModifiers(scores, moveType, philosopherTradition, frameworkTradition) {
    const modified = { ...scores };
    const move = MOVE_BONUSES[moveType];
    if (!move) return modified;

    // Apply bonus
    if (move.bonus_dim) {
      modified[move.bonus_dim] = Math.min(10, (modified[move.bonus_dim] || 0) + move.bonus);
    }

    // Type effectiveness for framework shift
    if (move.type_check && frameworkTradition && philosopherTradition) {
      const typeInfo = TYPE_CHART[frameworkTradition];
      if (typeInfo && typeInfo.strong === philosopherTradition) {
        modified._typeMultiplier = 1.5;
      }
    }

    return modified;
  }

  /**
   * Calculate damage from a judge evaluation.
   */
  calculateDamage(judgeScores, moveType, philosopherTradition, frameworkTradition) {
    const modified = this.applyMoveModifiers(judgeScores, moveType, philosopherTradition, frameworkTradition);
    const weightedScore = this.calculateWeightedScore(modified);
    const typeMultiplier = modified._typeMultiplier || 1.0;
    const moveMult = MOVE_BONUSES[moveType]?.damage_mult || 1.0;

    // Player damage to philosopher (higher score = more damage)
    let playerDamage = Math.max(3, Math.floor(weightedScore * 3.5 * moveMult * typeMultiplier));

    // Philosopher damage to player (lower score = more damage from philosopher)
    let philosopherDamage = Math.max(3, Math.floor((10 - weightedScore) * 2.5));

    return {
      playerDamage,
      philosopherDamage,
      weightedScore,
      typeMultiplier,
      typeEffective: typeMultiplier > 1.0,
    };
  }

  /**
   * Process a battle exchange.
   */
  processExchange(battleId, judgeScores, moveType, playerArg, philosopherArg, frameworkTradition) {
    const battle = this.battles.get(battleId);
    if (!battle || battle.status !== 'active') {
      return { error: 'Battle not active' };
    }

    const damage = this.calculateDamage(
      judgeScores,
      moveType,
      battle.philosopher.tradition,
      frameworkTradition
    );

    // Verbosity penalty — long philosopher speeches cost conviction
    const wordCount = philosopherArg ? philosopherArg.split(/\s+/).length : 0;
    let verbosityDamage = 0;
    if (wordCount > 200) {
      verbosityDamage = Math.floor((wordCount - 200) / 20); // 1 damage per 20 words over 200
      verbosityDamage = Math.min(verbosityDamage, 10); // cap at 10
    }

    // Apply damage
    battle.philosopherHp = Math.max(0, battle.philosopherHp - damage.playerDamage - verbosityDamage);
    battle.playerHp = Math.max(0, battle.playerHp - damage.philosopherDamage);
    battle.exchanges++;

    // Track moves for combo detection
    battle.comboTracker.push(moveType);
    battle.playerMoves.push({ moveType, argument: playerArg });
    battle.philosopherMoves.push({ argument: philosopherArg });
    battle.scores.push({ ...judgeScores, ...damage });

    // Check for Socratic debuff
    if (moveType === 'socratic_questioning') {
      battle._socraticDebuff = true;
    } else {
      battle._socraticDebuff = false;
    }

    // Check signature move threshold
    const shouldSignature = !battle.signatureMoveUsed &&
      battle.philosopherHp <= DEFAULT_PHILOSOPHER_HP * SIGNATURE_MOVE_THRESHOLD;

    // Detect combos
    const combo = this.detectCombo(battle.comboTracker);

    // Check win/lose conditions
    if (battle.philosopherHp <= 0) {
      battle.status = 'player_win';
    } else if (battle.playerHp <= 0) {
      battle.status = 'philosopher_win';
    } else if (battle.exchanges >= battle.maxExchanges) {
      battle.status = 'draw';
    }

    return {
      damage: { ...damage, verbosityDamage },
      battle: {
        playerHp: battle.playerHp,
        philosopherHp: battle.philosopherHp,
        exchanges: battle.exchanges,
        maxExchanges: battle.maxExchanges,
        status: battle.status,
      },
      shouldSignatureMove: shouldSignature,
      combo,
    };
  }

  /**
   * Process an "agree" exchange.
   * No contradiction: philosopher takes 8-15 damage, player takes 0.
   * Contradiction: player takes 25-40 damage, philosopher takes 0.
   */
  processAgreeExchange(battleId, agreeResult) {
    const battle = this.battles.get(battleId);
    if (!battle || battle.status !== 'active') {
      return { error: 'Battle not active' };
    }

    let playerDamage = 0;
    let philosopherDamage = 0;

    if (agreeResult.contradiction) {
      // Contradiction found — player takes heavy damage
      playerDamage = Math.floor(Math.random() * 16) + 25; // 25-40
      philosopherDamage = 0;
    } else {
      // No contradiction — philosopher takes moderate damage
      playerDamage = 0;
      philosopherDamage = Math.floor(Math.random() * 8) + 8; // 8-15
    }

    // Apply damage
    battle.playerHp = Math.max(0, battle.playerHp - playerDamage);
    battle.philosopherHp = Math.max(0, battle.philosopherHp - philosopherDamage);
    battle.exchanges++;

    // Track the move
    battle.playerMoves.push({ moveType: 'agree', argument: agreeResult.claim || '' });

    // Check win/lose conditions
    if (battle.philosopherHp <= 0) {
      battle.status = 'player_win';
    } else if (battle.playerHp <= 0) {
      battle.status = 'philosopher_win';
    } else if (battle.exchanges >= battle.maxExchanges) {
      battle.status = 'draw';
    }

    return {
      damage: { playerDamage, philosopherDamage },
      battle: {
        playerHp: battle.playerHp,
        philosopherHp: battle.philosopherHp,
        exchanges: battle.exchanges,
        maxExchanges: battle.maxExchanges,
        status: battle.status,
      },
    };
  }

  /**
   * Process a "reconstruct" exchange.
   * Goon one-shot: level <= 3 AND weighted_score >= 7 → philosopherHp = 0.
   * Philosopher 2x: weighted_score >= 5 → double damage multiplier.
   * Low score penalty: weighted_score < 4 → philosopher gets bonus damage.
   */
  processReconstructExchange(battleId, judgeScores, playerReconstruction, philosopherResponse) {
    const battle = this.battles.get(battleId);
    if (!battle || battle.status !== 'active') {
      return { error: 'Battle not active' };
    }

    // Calculate weighted score from reconstruct dimensions
    const weightedScore = (judgeScores.accuracy || 0) * 0.45 +
                          (judgeScores.charity || 0) * 0.25 +
                          (judgeScores.critique || 0) * 0.30;

    // Goon one-shot check
    const isGoon = (battle.philosopher.level || 1) <= 3;
    if (isGoon && weightedScore >= 7) {
      battle.philosopherHp = 0;
      battle.exchanges++;
      battle.playerMoves.push({ moveType: 'reconstruct', argument: playerReconstruction });
      battle.philosopherMoves.push({ argument: philosopherResponse || '' });
      battle.scores.push({ ...judgeScores, weightedScore, playerDamage: battle.philosopherHp, philosopherDamage: 0 });
      battle.status = 'player_win';

      return {
        damage: { playerDamage: this.battles.get(battleId) ? 999 : 999, philosopherDamage: 0, weightedScore },
        battle: {
          playerHp: battle.playerHp,
          philosopherHp: 0,
          exchanges: battle.exchanges,
          maxExchanges: battle.maxExchanges,
          status: battle.status,
        },
        oneShot: true,
      };
    }

    // Standard reconstruct damage
    let playerDamage;
    if (weightedScore >= 5) {
      // 2x damage multiplier for good reconstruction
      playerDamage = Math.max(3, Math.floor(weightedScore * 3.5 * 2.0));
    } else {
      playerDamage = Math.max(3, Math.floor(weightedScore * 3.5));
    }

    // Philosopher retaliation
    let philosopherDamage = Math.max(3, Math.floor((10 - weightedScore) * 2.5));

    // Low score penalty: bad reconstruction angers them
    if (weightedScore < 4) {
      philosopherDamage += 5;
    }

    // Apply damage
    battle.philosopherHp = Math.max(0, battle.philosopherHp - playerDamage);
    battle.playerHp = Math.max(0, battle.playerHp - philosopherDamage);
    battle.exchanges++;

    // Track moves
    battle.playerMoves.push({ moveType: 'reconstruct', argument: playerReconstruction });
    battle.philosopherMoves.push({ argument: philosopherResponse || '' });
    battle.scores.push({ ...judgeScores, weightedScore, playerDamage, philosopherDamage });

    // Check win/lose conditions
    if (battle.philosopherHp <= 0) {
      battle.status = 'player_win';
    } else if (battle.playerHp <= 0) {
      battle.status = 'philosopher_win';
    } else if (battle.exchanges >= battle.maxExchanges) {
      battle.status = 'draw';
    }

    return {
      damage: { playerDamage, philosopherDamage, weightedScore },
      battle: {
        playerHp: battle.playerHp,
        philosopherHp: battle.philosopherHp,
        exchanges: battle.exchanges,
        maxExchanges: battle.maxExchanges,
        status: battle.status,
      },
      oneShot: false,
    };
  }

  /**
   * Detect combo patterns.
   */
  detectCombo(moves) {
    const last3 = moves.slice(-3);
    if (last3.length < 3) return null;

    // Socratic Trap: Socratic → Socratic → Counterexample
    if (last3[0] === 'socratic_questioning' &&
        last3[1] === 'socratic_questioning' &&
        last3[2] === 'counterexample') {
      return { name: 'Socratic Trap', bonus: 5, description: 'Weakened their position, then struck!' };
    }

    // Case-and-Principle: Counterexample → Framework Shift → Reductio
    if (last3[0] === 'counterexample' &&
        last3[1] === 'framework_shift' &&
        last3[2] === 'reductio') {
      return { name: 'Case-and-Principle', bonus: 5, description: 'From particular to general to absurd!' };
    }

    // Dialectical Ascent: Framework Shift → Socratic → Framework Shift
    if (last3[0] === 'framework_shift' &&
        last3[1] === 'socratic_questioning' &&
        last3[2] === 'framework_shift') {
      return { name: 'Dialectical Ascent', bonus: 5, description: 'Transcended the framework entirely!' };
    }

    return null;
  }

  /**
   * Mark signature move as used.
   */
  useSignatureMove(battleId) {
    const battle = this.battles.get(battleId);
    if (battle) {
      battle.signatureMoveUsed = true;
    }
  }

  /**
   * Calculate XP reward.
   */
  calculateReward(battleId) {
    const battle = this.battles.get(battleId);
    if (!battle) return null;

    const avgScore = battle.scores.reduce((sum, s) => sum + s.weightedScore, 0) / battle.scores.length;
    let xp = 0;

    if (battle.status === 'player_win') {
      xp = Math.round(avgScore * 10 * (battle.philosopher.level || 1));
    } else if (battle.status === 'draw') {
      xp = Math.round(avgScore * 5 * (battle.philosopher.level || 1));
    } else {
      xp = Math.round(avgScore * 3 * (battle.philosopher.level || 1));
    }

    return {
      xp,
      avgScore,
      status: battle.status,
      exchanges: battle.exchanges,
    };
  }

  /**
   * End and clean up a battle.
   */
  endBattle(battleId) {
    const reward = this.calculateReward(battleId);
    this.battles.delete(battleId);
    return reward;
  }
}

module.exports = new BattleEngine();
