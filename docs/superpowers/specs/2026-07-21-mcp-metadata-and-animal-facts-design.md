# MCP Metadata and Animal Facts Design

## Objective

Improve the Walmart demo MCP server's machine-readable tool documentation and add a zero-argument tool that returns a random animal fact from a bundled JSONL dataset.

## Scope

- Keep the four existing REST endpoints and four existing MCP behaviors intact.
- Improve the existing MCP tools' `tools/list` metadata without including quota or cost language.
- Add `get_random_animal_fact` as a fifth MCP tool.
- Do not add a REST endpoint for animal facts.
- Keep the MCP endpoint public and stateless as it is today.

## MCP Tool Metadata

Each MCP tool will publish enough information for an agent to select and invoke it without relying on Swagger or the repository README:

- A concise description that explains when to use the tool.
- Descriptions for every input argument, including identifier formats and inclusive date-range semantics.
- A structured output schema derived from concrete typed return definitions.
- Expected not-found or invalid-input behavior where it materially helps tool selection or recovery.

The product search description will explain that it accepts natural-language product keywords. The product-detail description will identify `product_id` as the numeric Walmart item identifier returned by search. The order tools will explain the `WM-DEMO-####` identifier shape, inclusive date filtering, default date window, summary/detail distinction, and fake teaching-data status.

## Animal Facts Dataset

`services/ecommerce-demo-api/animal_facts.jsonl` will be bundled into the container. Each non-empty line will be a JSON object with exactly the public fields needed by the tool:

```json
{"animal":"Octopus","fact":"An octopus has three hearts."}
```

The initial dataset will contain a small curated collection of broadly established facts. Records require non-empty string values for `animal` and `fact`.

## Animal Facts Service

`services/ecommerce-demo-api/animal_facts_service.py` will own file parsing and selection. `AnimalFactsService` will:

1. Resolve the bundled JSONL file by default while allowing a test fixture path.
2. Parse and validate all records once during construction.
3. Reject malformed JSON, missing fields, non-string fields, blank values, or an empty dataset with a clear `ValueError` identifying the data problem.
4. Return a fresh dictionary selected with `random.choice()` so callers cannot mutate the stored record.

Loading once is appropriate because the bundled dataset is small. It also moves file and format failures to application startup instead of producing intermittent request failures.

## Composition and Data Flow

`app.py` will construct one `AnimalFactsService` and pass it to `create_mcp_server`. The MCP server will register:

```text
get_random_animal_fact() -> {"animal": string, "fact": string}
```

The tool takes no arguments. FastMCP will expose its description and empty input schema through `tools/list`; calls will select one in-memory record and return it as structured content.

## Packaging and Documentation

The Dockerfile will copy `animal_facts.jsonl` into `/app` with the Python modules and existing order fixture. The service README route/tool table and structure section will list the fifth MCP-only tool and its files.

## Testing

Tests will be written before production changes and will verify:

- A seeded or patched selector returns a known record without mutating stored data.
- Empty and malformed JSONL inputs fail clearly.
- MCP discovery returns exactly the five intended tools.
- The live `tools/list` result contains descriptions, argument descriptions, and useful output schemas.
- Calling `get_random_animal_fact` returns one of the bundled structured records.
- The complete existing service test suite remains green.

## Non-goals

- Animal filtering, searching, categories, or user-supplied arguments.
- Runtime dataset editing or remote fact retrieval.
- A new REST animal-fact route.
- Deployment or publication as part of this change.
