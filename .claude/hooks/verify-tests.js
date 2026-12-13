// verify-tests.js
// Stop hook: when Claude tries to finish, run the tests.
// If they fail, block the stop and send the failures back so Claude fixes them.

const { spawnSync } = require("child_process");

let input = "";
process.stdin.on("data", (chunk) => (input += chunk));

process.stdin.on("end", () => {
  let data = {};
  try {
    data = JSON.parse(input || "{}");
  } catch (e) {
    // Unreadable input: still verify below.
  }

  // 1. Loop guard: if we already sent Claude back once, let it stop this time.
  if (data.stop_hook_active) process.exit(0);

  const cwd = process.env.CLAUDE_PROJECT_DIR || data.cwd || process.cwd();

  // 2. Skip when nothing changed: no code changes = nothing to verify.
  const changes = spawnSync("git status --porcelain", { cwd, encoding: "utf8", shell: true });
  if (changes.status === 0 && changes.stdout.trim() === "") process.exit(0);

  // 3. Run the tests.
  const run = spawnSync("uv run pytest -q", { cwd, encoding: "utf8", shell: true, timeout: 110000 });
  if (run.status === 0) process.exit(0);

  // 4. Tests failed (or could not run): block the stop with the reason.
  const output = ((run.stdout || "") + (run.stderr || "")).trim().split(/\r?\n/).slice(-30).join("\n");
  const reason = run.error
    ? `Could not run the tests (${run.error.message}). Do not report the task as done; tell the user the tests could not be run.`
    : `Tests are failing, so the task is not done. Fix the failures below, then run uv run pytest -q again.\n\n${output}`;

  process.stdout.write(JSON.stringify({ decision: "block", reason }));
  process.exit(0);
});