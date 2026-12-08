# Research and reading list

These sources informed the tutorial structure and future development ideas. They are references, not material to reproduce. Explanations, exercises, examples, and code for the tutorial should be original, with applicable sources credited.

## Start here

- [Etsy Gifting Assistant: From Prototype to Production](https://www.youtube.com/watch?v=CS5HojyZ5FE) — a compact Interrupt 2026 talk by an Etsy engineer covering a LangChain v1 ReAct gifting agent, listing tools, recipient memory, repeated-tool-call “spin,” hallucinated listing IDs, Pass-K trajectory tests, outcome judges, simulation, and online/offline parity. This is a particularly strong optional guided-trace example.
- [DoorDash: Ask DoorDash engineering overview](https://careersatdoordash.com/blog/building-doordash-assistant-an-engineering-overview/) — the beginning of the strongest public end-to-end production series found for domain agents, grounding, tools, memory, tracing, and evaluation.
- [Shopify: Building Production-Ready Agentic Systems](https://shopify.engineering/building-production-ready-agentic-systems) — useful for human-calibrated judges, procedural checks, user simulation, reward hacking, and the evolution of a production tool surface.
- [Amazon Science: the technology behind Rufus](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus) — the clearest first-party overview of Rufus's shopping-specific model and grounding sources.
- [Kakao AI Shopping Mate](https://arxiv.org/abs/2505.23006) — a detailed deployed workflow-graph shopping assistant with bounded states, typed tools, state-specific context, and evaluation.

## DoorDash: agents, traces, memory, and evaluation

- [Ask DoorDash: engineering overview](https://careersatdoordash.com/blog/building-doordash-assistant-an-engineering-overview/) — gateway, orchestrator, restaurant and grocery domains, and live grounding.
- [Part 2: Intelligence](https://careersatdoordash.com/blog/building-ask-doordash-part-two-intelligence/) — the agent intelligence and behavior layer.
- [Part 3: Evaluation](https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/) — transcript capture, rubrics, simulation, judge calibration, and rollout controls.
- [Part 4: A platform for building and evolving agents](https://careersatdoordash.com/blog/building-ask-doordash-part-four-a-platform-for-building_and_evolving_agents/) — A2A domain-agent routing, shared MCP tools, session state, artifacts, memory, and production platform concerns.
- [DoorDash LLM-as-a-judge methodology](https://careersatdoordash.com/blog/doordash-llm-as-a-judge-evaluating-natural-language-search/) — a practical example of building and validating a judge rather than assuming its scores are correct.
- [Build, Judge, Optimize](https://arxiv.org/abs/2603.03565) — multi-faceted, conditionally activated checks and human-calibrated judges for a production grocery assistant.

DoorDash is the best public evidence found for the larger system shape. Its company-reported usage and performance figures should remain attributed to DoorDash.

## Etsy: a gifting specialist and API boundaries

- [Etsy Gifting Assistant: From Prototype to Production](https://www.youtube.com/watch?v=CS5HojyZ5FE) — the key LangChain/Interrupt recording. The presented system is one gifting-focused agent with tools and memory, not a disclosed A2A service.
- [Interrupt 2026 recording library](https://interrupt.langchain.com/recordings) — the official event library containing the Etsy recording.
- [How Etsy AI Assistants Work](https://help.etsy.com/hc/en-us/articles/27283630080151-How-Etsy-AI-Assistants-Work) — Etsy's current user-facing description of the gifting assistant and listing/search capabilities.
- [Etsy Open API reference](https://developers.etsy.com/documentation/reference) — the documented listing and seller API surface.
- [Etsy authentication](https://developers.etsy.com/documentation/essentials/authentication/) — API key and OAuth requirements.
- [Current Etsy OpenAPI specification](https://www.etsy.com/openapi/generated/oas/3.0.0.json) — the machine-readable contract.
- [Etsy API terms](https://www.etsy.com/legal/api/) — important restrictions on access, scraping, caching, machine-learning use, and checkout behavior.

Tutorial boundary: Etsy is an excellent production story and trace example, but attendee-by-attendee API approval is too risky for a 90-minute class. The recording does not establish Etsy MCP or A2A. If Etsy-shaped data is used, prefer an authorized, pinned fixture and do not imply a live Etsy integration.

## Amazon Rufus: grounding and production architecture

- [The technology behind Rufus](https://www.amazon.science/blog/the-technology-behind-amazons-genai-powered-shopping-assistant-rufus) — catalog, reviews, Q&A, web grounding, and shopping-model context.
- [Rufus architecture and scaling with Amazon Bedrock](https://aws.amazon.com/blogs/machine-learning/how-rufus-scales-conversational-shopping-experiences-to-millions-of-amazon-customers-with-amazon-bedrock/) — model routing, parallel tools, live catalog/order data, account memory, and bounded action services.
- [Prime Day scaling](https://aws.amazon.com/blogs/machine-learning/scaling-rufus-the-amazon-generative-ai-powered-conversational-shopping-assistant-with-over-80000-aws-inferentia-and-aws-trainium-chips-for-prime-day/) — multi-region inference, streaming, batching, latency, and cost concerns.
- [Multi-node inference with Trainium and vLLM](https://aws.amazon.com/blogs/machine-learning/how-amazon-scaled-rufus-by-building-multi-node-inference-using-aws-trainium-chips-and-vllm/) — a detailed production serving/control-plane view.
- [Parallel decoding and query-planner latency](https://aws.amazon.com/blogs/machine-learning/how-rufus-doubled-their-inference-speed-and-handled-prime-day-traffic-with-aws-ai-chips-and-parallel-decoding/) — useful for showing that planner and tool latency belong in traces.
- [Building a Production Shopping Agent at Scale](https://doi.org/10.1145/3805712.3808408) — the SIGIR 2026 industry paper; it confirms production scope, while the public AWS material contains more implementation detail.
- [AWS re:Invent Rufus architecture talk](https://www.youtube.com/watch?v=CQCXPILHYtE) — the strongest public video found for the serving and grounding story.

The Rufus architecture in the planning notes is a synthesis across first-party sources, not one published Amazon reference architecture. Company-reported scale, latency, cost, and business outcomes are not independent causal evidence.

## Shopify and grounded production systems

- [Shopify Sidekick production architecture and evals](https://shopify.engineering/building-production-ready-agentic-systems) — calibrated judges, simulator-driven evaluation, procedural checks, and reward-hacking lessons.
- [Shopify Flow generation agent](https://shopify.engineering/fine-tuning-agent-shopify-flow) — typed intermediate representation, exact round-trip validation, schema drift, weekly feedback loops, and an important case where promising offline results initially performed poorly in a canary.
- [Shopify ICML production-agent talk](https://slideslive.com/39043876/building-production-ready-agentic-systems-architecture-llmbased-evaluation-and-grpo-training) — a visual complement covering architecture, MCP, evaluation, constrained generation, and training.
- [Cite Before You Speak](https://arxiv.org/abs/2503.04830) — claim-level evidence attribution and refusal when evidence is insufficient.

## Educational structure

- [PyData Global 2026 CFP](https://pydata.org/global2026/call-for-proposals) — format and submission expectations.
- [AI Engineer World's Fair 2026 program](https://www.ai.engineer/worldsfair/2026/llms-full.md) — examples of current agent-engineering session framing.
- [SIGIR Agentic Recommender Systems tutorial](https://agenticrecsys.github.io/sigir2026/) — recommender-agent concepts and research structure.
- [R2LLMs: Retrieval and Ranking for LLMs](https://ielab.io/tutorials/r2llms.html) — retrieval and ranking foundations.
- [Personalized RAG to Agent](https://applied-machine-learning-lab.github.io/SIGIR2026_PRAG_Tutorial/) — personalization across retrieval and agentic systems.
- [ODSC: Build an Evaluation Harness for Your AI Agent](https://odsc.ai/speakers-portfolio/how-to-build-an-evaluation-harness-for-your-ai-agent/) — applied evaluation-harness framing.
- [DeepLearning.AI: Evaluating AI Agents](https://www.deeplearning.ai/courses/evaluating-ai-agents) — a respected course structure for agent evaluation.
- [Prior PyData PDF-querying workshop](https://cfp.pydata.org/pydataglobal2025/talk/QREPPX/) and its [public repository](https://github.com/hugobowne/AI-for-SWEs) — precedent for a complete, guided notebook and self-contained workshop materials.

## Datasets and evaluation references

- [TREC Product Search corpus](https://huggingface.co/datasets/trec-product-search/product-search-corpus), [search task](https://trec-product-search.github.io/search), and [recommendation task](https://trec-product-search.github.io/recommendations) — realistic public product and task fixtures. Use a small pinned subset; do not turn the tutorial into a ranking-metrics course.
- [Amazon ESCI dataset](https://github.com/amazon-science/esci-data) — another possible product-search fixture.
- [WebShop](https://arxiv.org/abs/2207.01206) — an early grounded shopping environment.
- [tau-bench](https://arxiv.org/abs/2406.12045) and its [repository](https://github.com/sierra-research/tau-bench) — evaluation of tool-using agents in multi-turn settings.
- [ShoppingBench](https://ojs.aaai.org/index.php/AAAI/article/download/40640/44601) and its [repository](https://github.com/yjwjy/ShoppingBench) — broader shopping-agent evaluation.
- [EComAgentBench](https://arxiv.org/abs/2606.17698) and its [repository](https://github.com/Morizeyao/EComAgentBench_) — a recent ecommerce-agent benchmark.
- [Verifiable User Simulation](https://arxiv.org/abs/2606.14474) — an ambitious future direction for controlled shopper simulation, not part of the beginner core.

## Optional protocols, subagents, and gifting services

- [Google's developer guide to AI agent protocols](https://developers.googleblog.com/en/developers-guide-to-ai-agent-protocols/) — runnable demonstration combining ADK, MCP, A2A, UCP, AP2, A2UI, and AG-UI. It is reference/demo material, not production evidence.
- [Universal Commerce Protocol](https://github.com/Universal-Commerce-Protocol/ucp) and [official samples](https://github.com/Universal-Commerce-Protocol/samples) — concrete capability and state contracts, including an ADK/A2A retail sample.
- [Shopify carts and checkout](https://shopify.dev/docs/agents/carts-and-checkout) and [`ucp-cli`](https://github.com/Shopify/ucp-cli) — typed cart/checkout and merchant-handoff examples.
- [Agentic Commerce Protocol](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol) and [Google AP2](https://github.com/google-agentic-commerce/AP2) — evolving reference specifications, not proof of deployed autonomous purchasing.
- [Goody MCP gifting flow](https://developer.ongoody.com/mcp/gifting-flow) — a real hosted MCP gifting surface with sandbox documentation and explicit confirmation boundaries. It is MCP, not A2A.
- [Canva MCP](https://www.canva.dev/docs/mcp/) and [Gamma MCP](https://developers.gamma.app/mcp) — possible future creative specialists. Their documented public surfaces are MCP/API rather than A2A.
- [Anthropic's multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) — useful production lessons about orchestrators, bounded delegation, tracing, evaluation, and the cost of multi-agent systems; it is not a commerce case.

## Evidence labels to preserve

- **Production evidence:** a first-party source or paper explicitly describes live deployment, production traffic, or an online experiment.
- **Research:** a paper or benchmark may supply useful design patterns without proving deployment.
- **Reference/demo:** runnable protocol or sample code demonstrates wiring, not production reliability or safety.
- Company-reported adoption, latency, cost, and business outcomes must remain attributed.
- MCP, A2A, REST, and commerce protocols are different interfaces. Do not call an MCP or REST service A2A without a documented A2A boundary.
- Public protocol repositories do not prove that autonomous checkout is broadly deployed or safe.
