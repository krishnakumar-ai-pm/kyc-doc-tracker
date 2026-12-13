// protect-files.js
// PreToolUse hook: blocks the agent from touching .env files or a secrets/ folder,
// via file tools (Edit/Write/MultiEdit) OR shell commands (Bash).
// FAIL-CLOSED: if anything goes wrong inside this hook, it BLOCKS (exit 2).

const path = require("path");

function block(reason) {
  console.error(reason);
  process.exit(2);
}

let input = "";
process.stdin.on("data", (chunk) => (input += chunk));

process.stdin.on("end", () => {
  try {
    const data = JSON.parse(input);
    const toolName = data.tool_name || "";
    const toolInput = data.tool_input || {};

    let blockedTarget = null;

    if (toolName === "Bash") {
      const command = (toolInput.command || "").replace(/\\/g, "/").toLowerCase();
      const touchesEnv = /\.env(\.[a-z0-9_-]+)?\b/.test(command);
      const touchesSecrets = command.includes("secrets/");
      if (touchesEnv || touchesSecrets) {
        blockedTarget = `shell command: ${toolInput.command}`;
      }
    } else {
      const filePath = toolInput.file_path || "";
      const normalized = filePath.replace(/\\/g, "/").toLowerCase();
      const fileName = path.posix.basename(normalized);
      const isEnvFile = fileName === ".env" || fileName.startsWith(".env.");
      const isInSecrets = normalized.includes("/secrets/");
      if (isEnvFile || isInSecrets) {
        blockedTarget = `file: ${filePath}`;
      }
    }

    if (blockedTarget) {
      block(
        `BLOCKED by protect-files hook (${toolName}) -> ${blockedTarget}. ` +
        `Secrets must not be touched by the agent. Ask the user to do this manually.`
      );
    }

    process.exit(0);
  } catch (err) {
    // Fail closed: a broken guard must never silently allow the action.
    block(`protect-files hook error (${err.message}). Blocking for safety.`);
  }
});