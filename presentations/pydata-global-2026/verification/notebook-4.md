# Notebook 4 verification

## Workshop Hub rehearsal

At 6:05 a.m. ET on December 7, 2026, a fresh workshop Hub kernel ran all five code cells in 14.92 seconds. Both comparison chats asked `Find plant-based milk.` Each search returned ten catalog products from the live service cache and the agent selected five cards. Chrome loaded the original catalog photos for all ten displayed cards.

| Chat | Catalog query | Memory in the model input |
| --- | --- | --- |
| Empty memory | `plant-based milk` | The memory lookup returned an empty list. |
| Saved Oatly preference | `Oatly oat-based milk` | The model received “I like Oatly oat-based milk.” after `load_memory`. |

The notebook embeds screenshots of the memory, catalog search, and card selection spans. The five IDs in each `present_search_results` call match the displayed cards in order.

- [First visit](https://phoenix.np-training.dev/redirects/traces/2db00b3202386aa59f773bbf0bbd6957)
- [Empty-memory chat](https://phoenix.np-training.dev/redirects/traces/42b14b63b7c0bcfb3995afef35f97b0f)
- [Saved-preference chat](https://phoenix.np-training.dev/redirects/traces/e6761d56dc2f34c4ec132249bc4d56ae)

Notebook 4 now imports the shared catalog loader shipped with Notebook 2. The rehearsal used the same catalog search implementation and Notebook 3 card renderer. Its in-memory store lasts for the notebook kernel across sessions. The 14.92-second timing is for cached searches in this run.
