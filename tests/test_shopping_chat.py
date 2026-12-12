import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


def _module(monkeypatch):
    notebooks = Path(__file__).resolve().parents[1] / "presentations/pydata-global-2026/notebooks"
    monkeypatch.syspath_prepend(str(notebooks))
    import pydata_course.shopping_chat as module
    return module


def _fake_adk(module, monkeypatch):
    class Sessions:
        def __init__(self):
            self.session = SimpleNamespace(events=["saved-event"])

        async def get_session(self, **_):
            return self.session

    class Memory:
        def __init__(self):
            self.saved = []

        async def add_session_to_memory(self, session):
            self.saved.append(session)

    class Runner:
        def __init__(self, **_):
            self.closed = False

        async def close(self):
            self.closed = True

    monkeypatch.setattr(module, "InMemorySessionService", Sessions)
    monkeypatch.setattr(module, "InMemoryMemoryService", Memory)
    monkeypatch.setattr(module, "Runner", Runner)
    return Sessions, Memory


class Catalog:
    def __init__(self):
        self.close_count = 0

    async def close(self):
        self.close_count += 1


def test_chat_imports_builds_widget_and_starter_callback(monkeypatch):
    module = _module(monkeypatch)
    Sessions, Memory = _fake_adk(module, monkeypatch)

    async def exercise():
        catalog = Catalog()
        chat = module.ShoppingChat("runtime", "agent", catalog)
        prompts = []

        async def fake_send(prompt):
            prompts.append(prompt)

        chat._send = fake_send
        chat.view.children[1].children[0].click()
        await chat._task

        assert prompts == [module.STARTERS[0][1]]
        assert all(control.disabled is False for control in chat._controls)
        old_session_id = chat._session_id
        await chat._save_visit()
        assert chat._session_id != old_session_id
        assert len(chat._memory.saved) == 1
        assert isinstance(chat._sessions, Sessions)
        assert isinstance(chat._memory, Memory)

        await chat.close()
        assert chat._runner.closed is True
        assert catalog.close_count == 1
        await chat.close()
        assert catalog.close_count == 1

    asyncio.run(exercise())


def test_rerunning_chat_closes_previous_runner_and_catalog(monkeypatch):
    module = _module(monkeypatch)
    _fake_adk(module, monkeypatch)
    module._active_chat = None
    monkeypatch.setattr(module, "display", lambda _view: None)

    async def exercise():
        first_catalog = Catalog()
        first = await module.open_shopping_chat("runtime", "agent", first_catalog)
        second_catalog = Catalog()
        second = await module.open_shopping_chat("runtime", "agent", second_catalog)

        assert first is not second
        assert first._runner.closed is True
        assert first_catalog.close_count == 1
        assert second._runner.closed is False

        await second.close()
        assert second_catalog.close_count == 1
        module._active_chat = None

    asyncio.run(exercise())


def test_chat_notebook_entry_imports_and_opens_chat(monkeypatch):
    module = _module(monkeypatch)
    notebook = Path(__file__).resolve().parents[1] / "presentations/pydata-global-2026/notebooks/05b_shopping_chat.ipynb"
    source = "\n".join(json.loads(notebook.read_text())["cells"][1]["source"])
    opened = []

    async def fake_open(runtime, agent, catalog):
        opened.append((runtime, agent, catalog))
        return "chat-widget"

    async def exercise():
        from IPython.core.interactiveshell import InteractiveShell

        shell = InteractiveShell()
        runtime = SimpleNamespace(model="model")
        with (
            patch("pydata_course.live.load_workshop_settings", return_value=(runtime, "catalog")),
            patch("pydata_course.shopping_agent.build_shopping_agent", return_value=("agent", "catalog")),
            patch.object(module, "open_shopping_chat", side_effect=fake_open),
        ):
            result = await shell.run_cell_async(
                source, transformed_cell=shell.transform_cell(source), store_history=False, silent=True,
            )
        assert result.error_in_exec is None

    asyncio.run(exercise())
    assert opened == [(SimpleNamespace(model="model"), "agent", "catalog")]
