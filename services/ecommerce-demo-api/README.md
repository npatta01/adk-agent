# Ecommerce teaching demo API

## Try a TV search

Search the saved workshop catalog for a 55-inch 4K TV under $400, then look up
one TV from the results. Run the check from the repository root.
[Install uv](https://docs.astral.sh/uv/)

```bash
uv run --python 3.12 workshop/local.py --check
```

Expect `returned 9 products` and `Verified product details` in the output.
The check uses recorded catalog data and requires no API keys or cloud services.
On the first run, `uv` may download Python and dependencies.

## Explore the API locally

From the repository root, start the service in fixture mode.

```bash
cd services/ecommerce-demo-api
PRODUCT_CATALOG_MODE=fixture uv run --python 3.12 uvicorn \
  ecommerce_demo_api.app:app --host 127.0.0.1 --port 8000
```

Open the interactive docs or use another terminal to repeat the search and look
up the workshop TV. [Interactive API docs](http://127.0.0.1:8000/docs)

```bash
curl --get --data-urlencode 'q=55-inch 4K TV under $400' \
  http://127.0.0.1:8000/v1/products/search
curl http://127.0.0.1:8000/v1/products/14566603957
```

The fixture also covers plant-based milk, Oatly oat-based milk, fresh Hass
avocados, corn tortillas, and canned black beans. These grocery records power
the Notebook 5c scenarios and the optional interactive shopping chat. Unrelated
searches return zero results. Recorded TV and milk values come from saved
workshop responses; grocery values are clearly marked constructed teaching
records in [the fixture manifest](ecommerce_demo_api/data/fixture_catalog.json).
TV search IDs without a saved detail return a sparse local detail with unknown
detail-only fields, while a valid milk ID without a saved detail returns HTTP
404 so the missing-product path remains teachable.

## REST and MCP

Call the REST routes directly from Python or `curl`. Connect an agent through
the Model Context Protocol (MCP) endpoint at `/mcp` to discover and call the
same operations as tools.

| Task | REST route | MCP tool |
| --- | --- | --- |
| Find products | `GET /v1/products/search?q=...` | `search_products` |
| Look up product details | `GET /v1/products/{product_id}` | `product_details` |
| List synthetic orders | `GET /v1/orders` | `list_orders` |
| Look up a synthetic order | `GET /v1/orders/{order_id}` | `get_order` |
| Get a random animal fact | `GET /v1/animal-facts/random` | `get_random_animal_fact` |

Order lists default to the last 30 days. `GET /health` shows service status.
REST response schemas and errors are documented at `/docs` and `/openapi.json`.
MCP clients get tool descriptions and input and output schemas through
`tools/list`. [Shared product search implementation](ecommerce_demo_api/product_service.py)

The experimental `/mcp-code` endpoint lets an agent run several product or
order tools within a single sandboxed Python program. It exposes `search` for
discovery and `execute` to run the program. End the program with a `return`
statement that returns a JSON-serializable value.
[Code Mode configuration and limits](ecommerce_demo_api/code_mode_mcp_server.py)

## Run the tests

From `services/ecommerce-demo-api`, run the service test suite.

```bash
uv run --python 3.12 pytest -q
```

## Live catalog and deployment

The hosted service checks Firestore for saved results before requesting fresh
Walmart data from Bright Data. A cache miss reserves one of the service’s
1,000 lifetime provider calls.
[Hosted API docs](https://ecommerce-demo-api-222609509207.us-east1.run.app/docs)

The deployment guide covers live provider setup, encrypted configuration, and
Cloud Run. [Cloud Run deployment guide](deploy/README.md)
