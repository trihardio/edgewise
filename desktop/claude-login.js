// Is the Claude Code CLI signed in? The app asks on every launch (D-181): the bots and the AI summaries run on it.
const { execFile } = require('child_process');

// Resolves 'in', 'out', 'missing' (no claude command) or 'unknown' (an answer it cannot read, so the app does not nag).
module.exports = function claudeStatus(PATH) {
  const env = { ...process.env, PATH };
  delete env.ANTHROPIC_API_KEY; // bot runs strip the key and use the subscription login, so that is the login to check
  return new Promise((resolve) => {
    execFile('claude', ['auth', 'status', '--json'], { env, timeout: 15000 }, (err, out) => {
      if (err && err.code === 'ENOENT') return resolve('missing');
      try {
        resolve(JSON.parse(out).loggedIn === true ? 'in' : 'out');
      } catch {
        resolve('unknown');
      }
    });
  });
};
