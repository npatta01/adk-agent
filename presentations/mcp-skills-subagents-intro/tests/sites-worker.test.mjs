import assert from "node:assert/strict";
import { access } from "node:fs/promises";
import test from "node:test";

let worker;
let workerImportError;
try {
  ({ default: worker } = await import(new URL("../worker/index.js", import.meta.url)));
} catch (error) {
  workerImportError = error;
}

function requireWorker() {
  assert.ok(worker, `Expected the Sites worker at worker/index.js. ${workerImportError?.message ?? ""}`);
  return worker;
}

test("serves existing static assets without fallback", async () => {
  const calls = [];
  const response = await requireWorker().fetch(new Request("https://example.test/assets/app.js"), {
    ASSETS: {
      fetch: async (request) => {
        calls.push(new URL(request.url).pathname);
        return new Response("asset", { status: 200 });
      },
    },
  });
  assert.equal(response.status, 200);
  assert.deepEqual(calls, ["/assets/app.js"]);
});

test("falls back to the deck for unknown HTML routes", async () => {
  const calls = [];
  const response = await requireWorker().fetch(new Request("https://example.test/workshop/intro", {
    headers: { accept: "text/html" },
  }), {
    ASSETS: {
      fetch: async (request) => {
        const pathname = new URL(request.url).pathname;
        calls.push(pathname);
        return new Response(pathname === "/index.html" ? "deck" : "missing", { status: pathname === "/index.html" ? 200 : 404 });
      },
    },
  });
  assert.equal(response.status, 200);
  assert.deepEqual(calls, ["/workshop/intro", "/index.html"]);
});

test("does not turn API or write failures into the deck", async () => {
  for (const request of [
    new Request("https://example.test/api/missing", { headers: { accept: "application/json" } }),
    new Request("https://example.test/workshop", { method: "POST", headers: { accept: "text/html" } }),
  ]) {
    let calls = 0;
    const response = await requireWorker().fetch(request, {
      ASSETS: { fetch: async () => { calls += 1; return new Response("missing", { status: 404 }); } },
    });
    assert.equal(response.status, 404);
    assert.equal(calls, 1);
  }
});

test("emits the files required by Sites packaging", async () => {
  await access(new URL("../dist/client/index.html", import.meta.url));
  await access(new URL("../dist/server/index.js", import.meta.url));
  await access(new URL("../dist/.openai/hosting.json", import.meta.url));
});
