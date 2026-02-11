/**
 * Session Manager — tracks conversation history per philosopher per player.
 * In-memory for now; upgrade to Redis later if needed.
 */

const MAX_HISTORY_LENGTH = 20; // Keep last 20 messages per session

class SessionManager {
  constructor() {
    /** @type {Map<string, Array<{role: string, content: string}>>} */
    this.sessions = new Map();
  }

  /**
   * Get session key from player and philosopher IDs.
   */
  _key(playerId, philosopherId) {
    return `${playerId}:${philosopherId}`;
  }

  /**
   * Get conversation history for a philosopher session.
   */
  getHistory(playerId, philosopherId) {
    const key = this._key(playerId, philosopherId);
    return this.sessions.get(key) || [];
  }

  /**
   * Add a message to the conversation history.
   */
  addMessage(playerId, philosopherId, role, content) {
    const key = this._key(playerId, philosopherId);
    if (!this.sessions.has(key)) {
      this.sessions.set(key, []);
    }
    const history = this.sessions.get(key);
    history.push({ role, content });

    // Trim to max length
    if (history.length > MAX_HISTORY_LENGTH) {
      history.splice(0, history.length - MAX_HISTORY_LENGTH);
    }
  }

  /**
   * Clear a specific philosopher session.
   */
  clearSession(playerId, philosopherId) {
    const key = this._key(playerId, philosopherId);
    this.sessions.delete(key);
  }

  /**
   * Clear all sessions for a player.
   */
  clearPlayer(playerId) {
    for (const key of this.sessions.keys()) {
      if (key.startsWith(`${playerId}:`)) {
        this.sessions.delete(key);
      }
    }
  }

  /**
   * Get session stats.
   */
  getStats() {
    return {
      totalSessions: this.sessions.size,
      totalMessages: Array.from(this.sessions.values()).reduce((sum, h) => sum + h.length, 0),
    };
  }
}

module.exports = new SessionManager();
