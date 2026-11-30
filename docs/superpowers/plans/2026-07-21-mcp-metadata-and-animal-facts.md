# MCP Metadata and Animal Facts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Improve all Walmart demo MCP tool definitions and add a zero-argument, JSONL-backed random animal-fact tool.

**Architecture:** A focused `AnimalFactsService` loads and validates bundled JSONL once and returns defensive copies selected with `random.choice`. FastMCP remains the public protocol boundary; typed dictionaries, annotated parameters, and concise docstrings generate richer `tools/list` metadata for the four existing tools and the new animal-fact tool.

**Tech Stack:** Python 3.12+, FastAPI, MCP Python SDK/FastMCP, Pydantic 2, pytest, httpx, uv

## Global Constraints

- Do not include quota or cost language in MCP tool metadata.
- Preserve all four existing REST routes and the behavior of the four existing MCP operations.
- `get_random_animal_fact` takes no arguments and is MCP-only.
- Animal facts are bundled read-only JSONL data; there is no remote retrieval or runtime editing.
- Do not deploy or publish this change.

---

### Task 1: JSONL-backed animal facts service

**Files:**
- Create: `services/ecommerce-demo-api/animal_facts_service.py`
- Create: `services/ecommerce-demo-api/animal_facts.jsonl`
- Create: `services/ecommerce-demo-api/test_animal_facts_service.py`

**Interfaces:**
- Produces: `AnimalFactsService(fixture: Path | None = None)`
- Produces: `AnimalFactsService.random_fact() -> dict[str, str]`

- [ ] **Step 1: Write failing service tests**

Create tests that write temporary JSONL fixtures and assert:

```python
def test_random_fact_returns_a_defensive_copy(tmp_path, monkeypatch):
    fixture = tmp_path / "facts.jsonl"
    fixture.write_text(
        '{"animal":"Octopus","fact":"An octopus has three hearts."}\n'
        '{"animal":"Cheetah","fact":"The cheetah is the fastest land animal."}\n'
    )
    monkeypatch.setattr(animal_facts_service.random, "choice", lambda records: records[0])
    facts = AnimalFactsService(fixture)
    selected = facts.random_fact()
    selected["fact"] = "changed"
    assert facts.random_fact() == {
        "animal": "Octopus",
        "fact": "An octopus has three hearts.",
    }
```

Parameterized invalid fixtures must cover an empty file, malformed JSON, a missing field, extra fields, non-string fields, and blank values; each construction must raise `ValueError` with the fixture line or dataset problem.

- [ ] **Step 2: Verify the tests fail for the missing module**

Run:

```bash
cd services/ecommerce-demo-api
uv run pytest -q test_animal_facts_service.py
```

Expected: collection fails because `animal_facts_service` does not exist.

- [ ] **Step 3: Implement the minimal service**

Implement a constructor that defaults to `Path(__file__).with_name("animal_facts.jsonl")`, skips blank lines, validates exact keys `animal` and `fact`, stores validated records privately, and raises clear `ValueError` messages. Implement `random_fact` as:

```python
def random_fact(self) -> dict[str, str]:
    return dict(random.choice(self._facts))
```

Create a newline-terminated JSONL file containing a small curated set of non-duplicated records.

- [ ] **Step 4: Verify the service tests pass**

Run `uv run pytest -q test_animal_facts_service.py` from the service directory.
Expected: all service tests pass.

- [ ] **Step 5: Commit the animal facts service**

```bash
git add services/ecommerce-demo-api/animal_facts_service.py services/ecommerce-demo-api/animal_facts.jsonl services/ecommerce-demo-api/test_animal_facts_service.py
git commit -m "feat: add JSONL animal facts service"
```

### Task 2: Rich MCP metadata and fifth tool

**Files:**
- Modify: `services/ecommerce-demo-api/pyproject.toml`
- Modify: `services/ecommerce-demo-api/mcp_server.py`
- Modify: `services/ecommerce-demo-api/app.py`
- Modify: `services/ecommerce-demo-api/test_app.py`

**Interfaces:**
- Consumes: `AnimalFactsService.random_fact() -> dict[str, str]`
- Changes: `create_mcp_server(products, orders, animal_facts) -> FastMCP`
- Produces MCP tool: `get_random_animal_fact() -> AnimalFact`

- [ ] **Step 1: Write failing MCP discovery and invocation tests**

Update the discovery assertion to require exactly five names, including `get_random_animal_fact`. Assert that:

- `search_walmart_products.inputSchema.properties.query.description` explains natural-language keywords.
- `get_walmart_product.inputSchema.properties.product_id.description` identifies a numeric Walmart item ID returned by search.
- `list_orders` documents inclusive dates and its output schema includes order summary fields.
- `get_order` documents the demo order ID shape and its output schema includes items.
- `get_random_animal_fact` has no input properties, documents random bundled selection, and has an output schema requiring `animal` and `fact`.
- No tool description contains `quota` or `cost`, case-insensitively.
- `session.call_tool("get_random_animal_fact", {})` succeeds and returns non-empty `animal` and `fact` structured content.

- [ ] **Step 2: Verify the focused MCP tests fail for the missing metadata/tool**

Run:

```bash
cd services/ecommerce-demo-api
uv run pytest -q test_app.py::test_mcp_exposes_five_documented_public_tools
```

Expected: failure because only four tools exist and current schemas lack the required descriptions.

- [ ] **Step 3: Add explicit typed MCP contracts**

Declare Pydantic as a direct dependency in `pyproject.toml`. In `mcp_server.py`, define `TypedDict` return contracts for product summaries/search results, product details, order summaries/details, and animal facts. Use `Annotated[..., Field(description=...)]` for every MCP parameter.

Use concise docstrings that explain tool selection and recovery behavior. Do not include quota or cost language. Keep implementation bodies as delegation to the existing services.

- [ ] **Step 4: Register the animal service and tool**

Construct `AnimalFactsService` once in `app.py`, pass it to `create_mcp_server`, and register:

```python
@mcp.tool()
def get_random_animal_fact() -> AnimalFact:
    """Return one randomly selected fact from the bundled animal dataset."""
    return animal_facts.random_fact()
```

- [ ] **Step 5: Verify the focused MCP test passes**

Run `uv run pytest -q test_app.py::test_mcp_exposes_five_documented_public_tools`.
Expected: the discovery and invocation assertions pass.

- [ ] **Step 6: Commit the MCP contract changes**

```bash
git add services/ecommerce-demo-api/pyproject.toml services/ecommerce-demo-api/mcp_server.py services/ecommerce-demo-api/app.py services/ecommerce-demo-api/test_app.py
git commit -m "feat: document MCP tools and add animal facts"
```

### Task 3: Packaging, user documentation, and regression verification

**Files:**
- Modify: `services/ecommerce-demo-api/Dockerfile`
- Modify: `services/ecommerce-demo-api/README.md`
- Modify: `services/ecommerce-demo-api/test_app.py`

**Interfaces:**
- Consumes: `animal_facts.jsonl` at `/app/animal_facts.jsonl` in the container.

- [ ] **Step 1: Write a failing packaging assertion**

Add a focused test that reads the Dockerfile and requires `animal_facts.jsonl` in the `COPY` instruction. Run it and confirm it fails before modifying the Dockerfile.

- [ ] **Step 2: Package the JSONL data**

Change the Dockerfile copy instruction so both `orders.json` and `animal_facts.jsonl` are available beside the application modules under `/app`.

- [ ] **Step 3: Update the service README**

Add `get_random_animal_fact` to the route/tool table and list `animal_facts_service.py` plus `animal_facts.jsonl` in the structure section. Describe automatic MCP discovery through `tools/list` and keep quota/cost language out of the new MCP metadata guidance.

- [ ] **Step 4: Run complete verification**

From `services/ecommerce-demo-api`, run:

```bash
uv run pytest -q
uv run python -m compileall -q .
docker build -t ecommerce-demo-api:verification .
```

Expected: all tests pass, compilation exits zero, and the container image builds successfully. If Docker is unavailable, report that limitation explicitly after completing the first two checks.

- [ ] **Step 5: Review the final diff**

Run `git diff --check` and inspect `git diff -- services/ecommerce-demo-api` for accidental unrelated changes, secrets, quota/cost language in MCP descriptions, and missing dataset packaging.

- [ ] **Step 6: Commit packaging and documentation**

```bash
git add services/ecommerce-demo-api/Dockerfile services/ecommerce-demo-api/README.md services/ecommerce-demo-api/test_app.py
git commit -m "docs: package and describe animal facts tool"
```
