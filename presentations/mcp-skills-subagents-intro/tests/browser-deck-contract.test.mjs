import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);
const verifierUrl = new URL("./verify-deck-browser.mjs", import.meta.url);
const artifactUrl = new URL("../mcp-skills-subagents-intro.html", import.meta.url);

test("browser verifier confirms the seventeen-slide deck and accessibility behavior", { timeout: 60_000 }, async () => {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 55_000);
  try {
    const { stdout } = await execFileAsync(process.execPath, [
      fileURLToPath(verifierUrl),
      "--artifact",
      artifactUrl.href,
    ], {
      cwd: new URL("..", import.meta.url),
      signal: controller.signal,
    });
    assert.match(stdout, /browser deck verification passed/i);
  } catch (error) {
    if (controller.signal.aborted) assert.fail("Browser deck verification exceeded 55 seconds and was terminated.");
    assert.fail(`Expected browser deck verification to pass. ${error.stderr ?? error.message}`);
  } finally {
    clearTimeout(timeout);
  }
});
