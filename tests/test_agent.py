
import pytest
from types import SimpleNamespace

import app.agent as agent


def test_run_investigation(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")

    captured = {}

    class FakeModels:
        def generate_content(self, **kwargs):
            captured.update(kwargs)

            return SimpleNamespace(
                text="Investigation completed successfully."
            )

    class FakeClient:
        def __init__(self, api_key):
            assert api_key == "test-api-key"
            self.models = FakeModels()

    monkeypatch.setattr(agent.genai, "Client", FakeClient)

    incident = {
        "application": "payment-service",
        "problem": "CPU at 95% and memory at 90%.",
        "environment": "production",
    }

    analysis = {
        "category": "High CPU Usage",
        "severity": "High",
    }

    result = agent.run_investigation(incident, analysis)

    assert result == "Investigation completed successfully."

    assert "payment-service" in captured["contents"]

    config = captured["config"]

    assert len(config.tools) == 3

    assert (
        config.automatic_function_calling.maximum_remote_calls
        == 4
    )


def test_agent_requires_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    incident = {
        "application": "payment-service",
        "problem": "HTTP 502 error",
        "environment": "production",
    }

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        agent.run_investigation(incident, {})
