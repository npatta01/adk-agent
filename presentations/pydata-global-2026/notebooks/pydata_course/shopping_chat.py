"""Run the workshop shopping agent from a Jupyter chat widget."""

import asyncio
from contextlib import suppress
from functools import partial
from html import escape
from uuid import uuid4

import ipywidgets as widgets
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from IPython.display import HTML, display

from .live import run_adk_turn_live
from .notebook_views import render_view
from .recipe_shopping import shop_recipe_ingredients
from .ui_tools import shopping_views


APP_NAME = "pydata_shopping_chat"
STARTERS = (
    ("Find TVs", 'Find two highly rated products for "55-inch 4K TV under $400". Show me product cards.'),
    ("Check an order", "Has demo order WM-DEMO-1003 shipped? When should it arrive?"),
    ("Shop for tacos", "Plan black bean tacos for four. Find tortillas and black beans in the store."),
)
STYLE = """
<style>
.shopping-chat .chat-message {
    border: 1px solid var(--jp-border-color2);
    border-radius: 10px;
    color: var(--jp-ui-font-color1);
    margin: 0.5rem 0;
    padding: 0.75rem 1rem;
}
.shopping-chat .chat-user { background: var(--jp-layout-color2); margin-left: 5%; }
.shopping-chat .chat-reply-text { white-space: pre-wrap; overflow-wrap: anywhere; }
.shopping-chat .chat-message p { margin: 0.45rem 0; }
</style>
"""


def _reply_html(turn):
    answer = turn["answer"]
    parts = [f'<p class="chat-reply-text">{escape(answer)}</p>'] if answer else []
    parts.extend(render_view(view) for view in shopping_views(turn))
    for event in turn["events"]:
        for response in event.get_function_responses():
            if response.name != shop_recipe_ingredients.__name__ or not response.response:
                continue
            for result in response.response.get("ingredients", []):
                query = result["ingredient"]
                if result.get("error"):
                    parts.append(f'<p>{escape(query)} · {escape(result["error"])}</p>')
                else:
                    parts.append(render_view({
                        "view": "search_results", "query": query, "products": result["products"],
                    }))

    if not parts:
        parts.append("<p>The agent returned no answer. Try sending another message.</p>")
    trace_url = turn["trace_url"]
    if trace_url and trace_url.startswith(("https://", "http://")):
        parts.append(
            f'<p><a href="{escape(trace_url)}" target="_blank" rel="noopener noreferrer">'
            'Open this turn in Phoenix</a></p>'
        )
        if not turn["phoenix_flush_ok"]:
            parts.append("<p>The trace exporter reported a problem.</p>")
    return "".join(parts)


class ShoppingChat:
    def __init__(self, runtime, agent, catalog):
        self._runtime = runtime
        self._catalog = catalog
        self._sessions = InMemorySessionService()
        self._memory = InMemoryMemoryService()
        self._runner = Runner(
            agent=agent, app_name=APP_NAME, session_service=self._sessions, memory_service=self._memory,
        )
        self._user_id = "demo-shopper"
        self._session_id = uuid4().hex
        self._task = None
        self._closed = False

        self._transcript = widgets.Output()
        self._status = widgets.HTML()
        # Sync the typed value before the widget delivers the Enter submit event.
        self._message = widgets.Text(
            description="Message", placeholder="Ask the shopping assistant…",
            style={"description_width": "initial"},
            layout=widgets.Layout(flex="1 1 16rem", min_width="0"),
        )
        send = widgets.Button(description="Send", button_style="primary", layout=widgets.Layout(width="auto"))
        new_visit = widgets.Button(description="Save visit & start new chat", layout=widgets.Layout(width="auto"))
        send.on_click(self._submit_message)
        self._message.on_submit(self._submit_message)
        new_visit.on_click(lambda _: self._start(self._save_visit, "Starting a new chat…"))

        starters = []
        for label, prompt in STARTERS:
            button = widgets.Button(description=label, layout=widgets.Layout(width="auto"))
            button.on_click(lambda _, text=prompt: self._submit(text))
            starters.append(button)
        self._controls = [self._message, send, new_visit, *starters]

        row = widgets.Layout(flex_flow="row wrap", grid_gap="0.5rem", width="100%")
        self.view = widgets.VBox(
            [widgets.HTML(STYLE), widgets.HBox(starters, layout=row), self._transcript,
             widgets.HBox([self._message, send, new_visit], layout=row), self._status],
            layout=widgets.Layout(width="100%", max_width="60rem"),
        )
        self.view.add_class("shopping-chat")

    def _submit_message(self, _):
        self._submit(self._message.value)

    def _submit(self, text):
        if prompt := text.strip():
            self._start(partial(self._send, prompt), "Shopping assistant is working…")

    def _start(self, action, status):
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._perform(action, status))

    async def _perform(self, action, status):
        for control in self._controls:
            control.disabled = True
        self._status.value = f'<span role="status">{escape(status)}</span>'
        try:
            await action()
        except Exception:
            self._status.value = '<span role="alert">The request failed. Try again.</span>'
        else:
            self._status.value = ""
        finally:
            for control in self._controls:
                control.disabled = False

    async def _send(self, prompt):
        self._message.value = ""
        self._transcript.append_display_data(HTML(
            '<article class="chat-message chat-user"><strong>You</strong>'
            f'<p class="chat-reply-text">{escape(prompt)}</p></article>'
        ))
        turn = await run_adk_turn_live(
            self._runtime, self._runner, prompt, user_id=self._user_id,
            session_id=self._session_id, trace_name="pydata-shopping-chat-turn",
        )

        self._transcript.append_display_data(HTML(
            '<article class="chat-message"><strong>Shopping assistant</strong>'
            f'{_reply_html(turn)}</article>'
        ))

    async def _save_visit(self):
        session = await self._sessions.get_session(
            app_name=APP_NAME, user_id=self._user_id, session_id=self._session_id,
        )
        if session is not None and session.events:
            await self._memory.add_session_to_memory(session)
        self._session_id = uuid4().hex
        self._transcript.outputs = ()
        self._message.value = ""

    async def close(self):
        if self._closed:
            return
        self._closed = True
        if self._task is not None and not self._task.done():
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task
        try:
            await self._runner.close()
        finally:
            await self._catalog.close()
            self.view.close()
            global _active_chat
            if _active_chat is self:
                _active_chat = None


_active_chat: ShoppingChat | None = None


async def open_shopping_chat(runtime, agent, catalog):
    """Display the supplied agent in a chat, replacing this kernel's previous widget."""
    global _active_chat
    if _active_chat is not None:
        await _active_chat.close()
    _active_chat = ShoppingChat(runtime, agent, catalog)
    display(_active_chat.view)
    return _active_chat
