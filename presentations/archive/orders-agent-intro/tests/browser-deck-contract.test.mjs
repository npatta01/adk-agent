import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);
const verifierUrl = new URL("./verify-deck-browser.mjs", import.meta.url);
const artifactUrl = new URL("../orders-agent-intro.html", import.meta.url);
const verifierTimeoutMs = 45_000;

test("browser verifier confirms the emitted deck has semantic navigation and accessibility hooks", { timeout: 50_000 }, async () => {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), verifierTimeoutMs);
  let stdout;
  try {
    ({ stdout } = await execFileAsync(process.execPath, [fileURLToPath(verifierUrl), "--artifact", artifactUrl.href], {
      cwd: new URL("..", import.meta.url),
      signal: controller.signal,
    }));
  } catch (error) {
    if (controller.signal.aborted) {
      assert.fail(`Browser deck verification exceeded the ${verifierTimeoutMs}ms timeout and was terminated.`);
    }
    assert.fail(`Expected browser deck verification to pass. ${error.stderr ?? error.message}`);
  } finally {
    clearTimeout(timeout);
  }

  assert.match(stdout, /browser deck verification passed/i);
});
