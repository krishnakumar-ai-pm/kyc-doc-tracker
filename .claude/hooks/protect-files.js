// protect-files.js
// PreToolUse hook: blocks the agent from touching .env files or a secrets/ folder,
// via file tools (Edit/Write/MultiEdit) OR via shell commands (Bash).

const path = require("path");

let input = "";
process.stdin.on("data", (chunk) => (input += chunk));

process.stdin.on("end", () => {
  const data = JSON.parse(input);
  const toolName = data.tool_name || "";
  const toolInput = data.tool_input || {};

  let blockedTarget = null;

  if (toolName === "Bash") {
    // --- Shell path: inspect the command text ---
    const command = (toolInput.command || "").replace(/\\/g, "/").toLowerCase();

    const touchesEnv = /\.env(\.[a-z0-9_-]+)?\b/.test(command);
    const touchesSecrets = command.includes("secrets/");

    if (touchesEnv || touchesSecrets) {
      blockedTarget = `shell command: ${toolInput.command}`;
    }
  } else {
    // --- File-tool path: inspect the target file ---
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
    console.error(
      `BLOCKED by protect-files hook (${toolName}) -> ${blockedTarget}. ` +
      `Secrets must not be touched by the agent. Ask the user to do this manually.`
    );
    process.exit(2);
  }

  process.exit(0);
});