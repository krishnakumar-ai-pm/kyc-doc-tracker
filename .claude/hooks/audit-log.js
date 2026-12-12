// audit-log.js
// PostToolUse hook: appends one JSON line per agent action to .claude/audit.log

const fs = require("fs");
const path = require("path");

let input = "";
process.stdin.on("data", (chunk) => (input += chunk));

process.stdin.on("end", () => {
  try {
    const data = JSON.parse(input);
    const toolInput = data.tool_input || {};

    const entry = {
      timestamp: new Date().toISOString(),
      session_id: data.session_id || "unknown",
      tool: data.tool_name || "unknown",
      target: toolInput.file_path || toolInput.command || "",
    };

    const projectDir = process.env.CLAUDE_PROJECT_DIR || data.cwd || process.cwd();
    const logFile = path.join(projectDir, ".claude", "audit.log");

    fs.appendFileSync(logFile, JSON.stringify(entry) + "\n");
  } catch (err) {
    console.error(`audit-log hook failed: ${err.message}`);
  }

  process.exit(0);
});