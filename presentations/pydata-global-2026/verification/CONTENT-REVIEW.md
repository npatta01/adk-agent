# Teaching notebook review

## Notebook 1 · Direct LLM calls and context

December 6, 2026. Notebook 0 is the setup check. Notebook 1 teaches how an application supplies context to a stateless model call. The attendee activity uses live LiteLLM calls through the workshop's OpenRouter and Phoenix settings.

1. Ask “What does 4K mean?” and keep the model's actual answer.
2. Send “How does that compare with 1080p?” as the only user message.
3. Start with the first question, append the actual assistant answer and the same follow-up, and send those three messages with the same system instruction.

Compare the two follow-up inputs in Phoenix. The standalone answer may guess 4K, so the visible request inputs establish which context was supplied. Show provider-reported token counts when available.

Open with what readers will learn and a linked contents list. Keep each step short, put the takeaway beside the result, and end with a recap. Each model call displays its own Phoenix link below the answer. The trace comparison uses **Input → Messages** for role cards and **Raw** for the exact JSON.

The illustrated opener reuses the workshop’s [fox and robot TV scene](../slides/sections/part1/assets/fox-tv-request-v1.png) alongside the two questions readers will try. It loads the source image from the workshop checkout.

The headings name the request patterns. The 4K question is the example. The two-line setup cell only imports and runs `load_workshop_settings`. All three request cells show LiteLLM’s `completion()` call, following the Part 0 example. The setup supplies the OpenRouter endpoint and output limit, and the tracing helper records the visible message list, including its system message. JupyterLab starts the kernel in the notebook folder so it can find the adjacent helper. The shared runtime names the Phoenix project from `JUPYTERHUB_USER` on the Hub and from the local username otherwise. The setup cell prints the selected project.

For slide integration, keep the existing 4K question and follow-up. Notebook 1 now includes an extra standalone call. The Part 0 slide examples remain illustrative.

### Verification

- `verify_contracts.py` checks that Notebook 1 sends the three intended message lists, records their Phoenix metadata, and displays an exact trace link for each call.
- The installed LiteLLM SDK's local mock transport exercised all three visible `completion()` calls with the expected messages, endpoint, and output limit. Each call produced a local span with matching input and a link to that span.
- The rendered notebook check confirmed six contents targets, five takeaways, and three clickable output links matching the local trace IDs.
- The illustrated opener renders with a local image path, alt text, and the six contents links.
- Two fresh local runs with different simulated Hub usernames passed the project name to the trace exporter, displayed the selected project, and produced distinct links for all three calls.

### Live Hub run

On December 6, 2026, all four code cells ran in 13.6 seconds in a fresh author kernel on the existing Hub’s shared Python 3.12.6. The model was `openrouter/openai/gpt-4.1-mini`. Phoenix returned one LLM span per call, and the recorded inputs matched the messages in the notebook.

| Request | Input tokens | Output tokens |
| --- | ---: | ---: |
| [Initial request](https://phoenix.np-training.dev/redirects/traces/32c220e6aab9029354cd3feff48ca021) | 25 | 99 |
| [Follow-up without history](https://phoenix.np-training.dev/redirects/traces/a7102dbb51cc20ac83c8285d83293fbe) | 28 | 54 |
| [Follow-up with history](https://phoenix.np-training.dev/redirects/traces/5bb070a0b684b1dfa0457b7c3b9cbed1) | 141 | 185 |

The follow-up on its own asked what “that” meant. With the earlier exchange, the response compared the two resolutions. This rehearsal supplied the original [Phoenix Raw input screenshot](../notebooks/assets/01-phoenix-follow-up-with-history-20261206.jpg). The temporary Hub snapshot was removed after the run.

### Live Hub run with Messages view

Notebook 1 now sends the [OpenInference role and content fields](https://github.com/Arize-ai/openinference/blob/main/spec/attributes/semantic-conventions.md#message) for input and output messages. The trace also carries the exact Raw request JSON.

On December 6, 2026, all four code cells ran in 13.52 seconds on the existing Hub. Phoenix returned the matching structured input and output for each span. For the follow-up with history, the signed-in viewer opened both **Input** and **Output** in **Messages**.

| Request | Input tokens | Output tokens |
| --- | ---: | ---: |
| [Initial request](https://phoenix.np-training.dev/redirects/traces/3b2cd91cc41946d71b36f1047ca790e4) | 25 | 105 |
| [Follow-up without history](https://phoenix.np-training.dev/redirects/traces/b6159624fd93ec99c6c4962458f3b208) | 28 | 48 |
| [Follow-up with history](https://phoenix.np-training.dev/redirects/traces/6bd65a2c95f2dcd39e9e13d3a277f634) | 147 | 221 |

This rehearsal supplied the first [formatted Phoenix screenshot](../notebooks/assets/01-phoenix-follow-up-with-history-messages-20261206.jpg).

### Live Hub run with trace metadata

The Notebook 0 setup span and the Notebook 2 TV search model span served as references. Notebook 1 now records the request settings, provider, requested and returned model, finish reason, reported token counts, and the span status for each direct call. The ADK spans also have fields for their agent sessions and tools. Those operations start in the later notebooks.

On December 6, 2026, all four code cells ran in 13.74 seconds on the existing Hub. Phoenix recorded three `OK` LLM spans in the author’s project with matching messages and outputs. OpenRouter returned `openai/gpt-4.1-mini` for the configured `openrouter/openai/gpt-4.1-mini` model. The request set a 2,048-token output limit. All three responses reported `stop`, zero cached input tokens, and zero reasoning tokens.

| Request | Input tokens | Output tokens | Estimated cost in Phoenix |
| --- | ---: | ---: | ---: |
| [Initial request](https://phoenix.np-training.dev/redirects/traces/4d4e056ff9c666293647c5882008040b) | 25 | 115 | $0.0002 |
| [Follow-up without history](https://phoenix.np-training.dev/redirects/traces/075f025ade167614330467d0c4b60299) | 28 | 43 | <$0.0001 |
| [Follow-up with history](https://phoenix.np-training.dev/redirects/traces/89d7d222e82e51a284675842f7a47dfd) | 157 | 241 | $0.0004 |

The cost column uses the display precision of the **Tokens and cost** popover. The notebook saves these outputs and embeds the initial call’s [Messages view](../notebooks/assets/01-phoenix-initial-request-messages-20261206.jpg) and [usage breakdown](../notebooks/assets/01-phoenix-initial-request-usage-20261206.jpg) beside its answer.

The standalone follow-up asked for clarification. With history, it compared 4K with 1080p. The notebook embeds the [Messages capture](../notebooks/assets/01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg) from the with-history span. The [Attributes capture](../notebooks/assets/01-phoenix-follow-up-with-history-metadata-attributes-20261206.jpg) shows metadata on the same span. The temporary Hub snapshot was removed after the run.
