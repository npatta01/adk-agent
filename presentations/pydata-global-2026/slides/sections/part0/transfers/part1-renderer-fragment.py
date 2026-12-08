"""Frozen rendering fragment for the transferred frames.

Source reference, not a standalone script: uses block, subsection, quotes,
paragraph, icon, code_source, code_frame, arrow and section helpers from
the original Part 0 renderer with transfers/part1-outline.md as source.
"""

# 5. The agent mechanism: a feedback loop with a separate response branch.
q = quotes(subsection(block(5), "Exact visible wording"))
agent = '<div class="p0-agent-world"><div class="p0-agent-boundary p0-loop-boundary"><h2>Agent</h2><div class="p0-agent-cycle" role="group" aria-label="The model can answer directly or request a tool. The runtime executes the tool and keeps its result in conversation state. Updated context enters the next model call, repeating the loop.">'
agent += '<svg class="p0-cycle-connectors" viewBox="0 0 1000 330" preserveAspectRatio="none" aria-hidden="true" focusable="false"><defs><marker id="agent-arrow-teal" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M1 1 L8 4.5 L1 8" fill="none" stroke="var(--teal)" stroke-width="1.6"/></marker><marker id="agent-arrow-purple" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M1 1 L8 4.5 L1 8" fill="none" stroke="var(--purple)" stroke-width="1.6"/></marker><marker id="agent-arrow-warm" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M1 1 L8 4.5 L1 8" fill="none" stroke="var(--warm)" stroke-width="1.6"/></marker></defs><path class="p0-cycle-request-path" d="M330 105 H465 V76 H620" marker-end="url(#agent-arrow-teal)"/><path class="p0-cycle-result-path" d="M795 132 V208" marker-end="url(#agent-arrow-teal)"/><path class="p0-cycle-return-path" d="M620 262 H450 V160 H330" marker-end="url(#agent-arrow-purple)"/><path class="p0-cycle-response-path" d="M190 183 V246" marker-end="url(#agent-arrow-warm)"/></svg>'
agent += '<div class="p0-cycle-node p0-cycle-model"><h3>LLM</h3>' + paragraph(q[0]) + '</div>'
agent += '<p class="p0-cycle-label p0-cycle-request-label">Tool request</p>'
agent += '<div class="p0-cycle-node p0-cycle-tool"><h3>' + icon("wrench") + 'Run a tool</h3>' + paragraph(q[1]) + '</div>'
agent += '<p class="p0-cycle-label p0-cycle-result-label">Tool result</p>'
agent += '<div class="p0-cycle-node p0-cycle-state"><h3>' + icon("messages-square") + 'Conversation state</h3>' + paragraph(q[2]) + '</div>'
agent += '<div class="p0-cycle-label p0-cycle-return-label"><strong>Next model call</strong>' + paragraph(q[3]) + '</div>'
agent += '<p class="p0-cycle-label p0-cycle-response-label"><span class="p0-desktop-label">Response</span><span class="p0-phone-label">Or, respond directly</span></p>'
agent += '<div class="p0-cycle-node p0-cycle-answer"><h3>Answer</h3>' + paragraph(q[4]) + '</div>'
agent += '</div></div></div>'
section("part0-agent", 5, agent, "p0-agent-slide", "0:30")


# 6. A connected loop: model request, Python execution, state, next call.
b = block(6)
definitions = quotes(subsection(b, "Exact visible function/tool explanation"))
q = quotes(subsection(b, "Exact visible exchange"))
tool_code = code_source(subsection(b, "Exact visible exchange"))
loop = '<div class="p0-tool-context" aria-label="Instructions and tool description supplied to the model"><div class="p0-context-instruction"><strong>System instructions</strong>' + paragraph(definitions[0]) + '</div><div class="p0-context-tool"><strong>Tool description</strong><code>search_products(query)</code>' + paragraph(definitions[1]) + '</div></div>'
loop += '<div class="p0-tool-cycle" role="group" aria-label="One user turn: the model requests a tool; Python runs it; the program records the result; the next model call receives that context">'
loop += '<div class="p0-loop-node request"><h2><span class="p0-step">1</span> Model requests a tool call</h2>' + code_frame(tool_code, "Requested operation · Python notation", "p0-tool-code") + '</div>'
loop += arrow("right", "cycle-right")
loop += '<div class="p0-loop-node execution"><h2><span class="p0-step">2</span> Python executes the function</h2><div class="p0-execution-result">' + icon("braces") + paragraph(q[0]) + '</div></div>'
loop += arrow("down", "cycle-down")
loop += '<div class="p0-loop-node recording"><h2><span class="p0-step">3</span> Program records the exchange</h2><div class="p0-recorded-state">' + icon("messages-square") + '<div><strong>Conversation state</strong>' + paragraph(q[1]) + '</div></div></div>'
loop += '<span class="p0-arrow cycle-left" aria-hidden="true">←</span>'
loop += '<div class="p0-loop-node continuing"><h2><span class="p0-step">4</span> Next model call receives the updated context</h2>' + paragraph(q[2]) + '</div>'
loop += '<span class="p0-arrow cycle-up" aria-hidden="true">↑</span></div>' + paragraph("One user turn", "p0-one-turn")
section("part0-loop", 6, loop, "p0-loop-slide", "1:15")
