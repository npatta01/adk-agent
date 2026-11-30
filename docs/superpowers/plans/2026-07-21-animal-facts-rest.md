# Animal Facts REST Endpoint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a documented `GET /v1/animal-facts/random` endpoint backed by the existing animal-facts service.

**Architecture:** FastAPI adds a thin synchronous route that calls the same `AnimalFactsService.random_fact()` instance used by MCP. A Pydantic response model makes both required string fields explicit in OpenAPI without changing the service or MCP contracts.

**Tech Stack:** Python 3.13, FastAPI, Pydantic, HTTPX, pytest, Google Cloud Build, Cloud Run

## Global Constraints

- The endpoint is `GET /v1/animal-facts/random` and accepts no parameters.
- A successful response is `200 OK` with required string fields `animal` and `fact`.
- Reuse the existing `AnimalFactsService`; do not duplicate selection logic or call MCP internally.
- Preserve the JSONL format, MCP contract, and existing REST endpoints.

---

### Task 1: Add and document the REST adapter

**Files:**
- Modify: `services/ecommerce-demo-api/test_app.py`
- Modify: `services/ecommerce-demo-api/app.py`
- Modify: `services/ecommerce-demo-api/README.md`

**Interfaces:**
- Consumes: `AnimalFactsService.random_fact() -> dict[str, str]`
- Produces: `GET /v1/animal-facts/random -> AnimalFactResponse`

- [ ] **Step 1: Write the failing request and OpenAPI test**

```python
@pytest.mark.asyncio
async def test_random_animal_fact_rest_endpoint_is_documented(monkeypatch):
    monkeypatch.setattr(
        service.animal_facts,
        "random_fact",
        lambda: {"animal": "Octopus", "fact": "Octopuses have three hearts."},
    )
    transport = httpx.ASGITransport(app=service.app)
    async with httpx.AsyncClient(
        transport=transport, base_url="https://demo.run.app"
    ) as client:
        response = await client.get("/v1/animal-facts/random")
        openapi = (await client.get("/openapi.json")).json()

    assert response.status_code == 200
    assert response.json() == {
        "animal": "Octopus",
        "fact": "Octopuses have three hearts.",
    }
    operation = openapi["paths"]["/v1/animal-facts/random"]["get"]
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    model_name = schema["$ref"].rsplit("/", 1)[-1]
    model = openapi["components"]["schemas"][model_name]
    assert set(model["required"]) == {"animal", "fact"}
    assert model["properties"]["animal"]["type"] == "string"
    assert model["properties"]["fact"]["type"] == "string"
```

- [ ] **Step 2: Run the focused test and verify RED**

Run: `cd services/ecommerce-demo-api && uv run pytest -q test_app.py::test_random_animal_fact_rest_endpoint_is_documented`

Expected: FAIL because the route returns `404` and is absent from OpenAPI.

- [ ] **Step 3: Add the response model and route**

In `app.py`, import `BaseModel`, define the REST response contract, and register the route before the parameterized product route can match it:

```python
from pydantic import BaseModel


class AnimalFactResponse(BaseModel):
    animal: str
    fact: str


@app.get("/v1/animal-facts/random", response_model=AnimalFactResponse)
def get_random_animal_fact():
    return animal_facts.random_fact()
```

- [ ] **Step 4: Document the REST route**

Add this row to the README endpoint table:

```markdown
| `GET /v1/animal-facts/random` | One randomly selected fact from the packaged dataset |
```

- [ ] **Step 5: Verify GREEN and the complete local service**

Run:

```bash
cd services/ecommerce-demo-api
uv run pytest -q test_app.py::test_random_animal_fact_rest_endpoint_is_documented
uv run pytest -q
bash -n deploy.sh
uv run python -m compileall -q .
git diff --check
```

Expected: focused test PASS, full suite reports 19 passed, and all remaining commands exit 0.

- [ ] **Step 6: Commit the implementation**

```bash
git add services/ecommerce-demo-api/app.py \
  services/ecommerce-demo-api/test_app.py \
  services/ecommerce-demo-api/README.md \
  docs/superpowers/plans/2026-07-21-animal-facts-rest.md
git commit -m "feat: expose animal facts over REST"
```

### Task 2: Deploy and verify the public route

**Files:**
- No source files change.

**Interfaces:**
- Consumes: `services/ecommerce-demo-api/deploy.sh`
- Produces: public Cloud Run `GET /v1/animal-facts/random`

- [ ] **Step 1: Deploy the exact Cloud Build image**

Run: `cd services/ecommerce-demo-api && ./deploy.sh`

Expected: Cloud Build succeeds, the script prints an immutable `sha256:` image, Cloud Run creates a ready revision, sends it 100% traffic, and restores `allUsers` invocation.

- [ ] **Step 2: Verify the live REST and MCP contracts**

Run requests against `https://ecommerce-demo-api-222609509207.us-east1.run.app` and confirm:

```text
GET /health -> 200
GET /docs -> 200
GET /openapi.json -> contains /v1/animal-facts/random
GET /v1/animal-facts/random -> 200 with non-empty animal and fact strings
MCP tools/list -> still contains five tools
MCP get_random_animal_fact -> succeeds
```

- [ ] **Step 3: Push and update PR 5**

```bash
git push origin codex/mcp-animal-facts
```

Update PR 5 to list the new REST endpoint, 19-test verification, deployed revision, and live checks.
