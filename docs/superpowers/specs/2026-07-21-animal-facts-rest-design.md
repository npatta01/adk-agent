# Animal Facts REST Endpoint Design

## Objective

Expose the existing random animal-fact capability through Swagger while preserving the existing MCP tool.

## API contract

- Method and path: `GET /v1/animal-facts/random`
- Success status: `200 OK`
- Response body:

  ```json
  {
    "animal": "Honeybee",
    "fact": "Honeybees communicate food locations through a waggle dance."
  }
  ```

- Both response fields are required strings and appear in the generated OpenAPI schema.
- The endpoint accepts no parameters.

## Architecture and data flow

FastAPI calls the existing process-wide `AnimalFactsService.random_fact()` instance. The service randomly selects a record from the packaged `animal_facts.jsonl` dataset and returns a copy. The REST endpoint and MCP `get_random_animal_fact` tool therefore share one source of data and selection behavior without calling each other through a protocol.

## Error handling

The dataset is validated when `AnimalFactsService` is constructed. Invalid, empty, or missing packaged data prevents application startup rather than returning an undocumented runtime response. No new endpoint-specific error state is introduced.

## Testing and documentation

- Add a request-level test proving the REST route returns `200` and the expected response shape.
- Assert the generated OpenAPI document contains the route and its structured response schema.
- Keep the existing MCP discovery and invocation tests unchanged.
- Add the REST route to the service README endpoint table.
- Verify the full test suite, syntax/compile checks, deployed Swagger route, and a live request after deployment.

## Scope

This change adds only the REST adapter, schema, tests, and documentation. It does not change the JSONL format, random-selection behavior, MCP contract, or other REST endpoints.
