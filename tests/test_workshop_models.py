from google.adk.models.lite_llm import LiteLlm


def test_model_defaults_to_the_existing_gemini_model_through_openrouter(monkeypatch):
    from workshop.models import create_model

    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.setenv("GOOGLE_MODEL", "gemini-legacy-model")
    model = create_model()

    assert isinstance(model, LiteLlm)
    assert model.model == "openrouter/google/gemini-3.1-flash-lite"


def test_model_reads_the_current_configuration_after_environment_loading(monkeypatch):
    from workshop.models import create_model

    monkeypatch.setenv("OPENROUTER_MODEL", "openai/gpt-4.1-mini")
    first = create_model()
    monkeypatch.setenv("OPENROUTER_MODEL", "openrouter/google/gemini-3.1-flash-lite")
    second = create_model()

    assert first.model == "openrouter/openai/gpt-4.1-mini"
    assert second.model == "openrouter/google/gemini-3.1-flash-lite"
