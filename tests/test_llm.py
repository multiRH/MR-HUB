"""Language-model factory, JSON answers, usage tracking and prompt files (no real model is called)."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from mr_hub.core.config import OPENROUTER_URL, Settings, load_settings
from mr_hub.core.llm import LLMError, UsageTracker, ask_json, extract_json, make_chat_model
from mr_hub.core.prompts import PromptError, load_prompt
from mr_hub.research import summarize
from tests.conftest import REPO_ROOT, fake_model

PROMPT = ChatPromptTemplate.from_messages([("system", "Answer in JSON."), ("human", "{question}")])


class Answer(BaseModel):
    value: int


def test_factory_needs_key(tmp_path: Path) -> None:
    with pytest.raises(LLMError, match="OPENROUTER_API_KEY"):
        make_chat_model(Settings(root=tmp_path), "any/model")


def test_factory_configures_openrouter(tmp_path: Path) -> None:
    model = make_chat_model(Settings(root=tmp_path, openrouter_api_key="sk-test"), "vendor/model")
    assert model.model_name == "vendor/model"
    assert model.openai_api_base == OPENROUTER_URL
    assert model.extra_body == {"usage": {"include": True}}
    assert "sk-test" not in repr(model)


def test_settings_hide_key_and_read_models(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-secret")
    monkeypatch.setenv("MRHUB_SUMMARY_MODEL", "vendor/writer")
    settings = load_settings(tmp_path)
    assert settings.openrouter_api_key == "sk-secret"
    assert settings.summary_model == "vendor/writer"
    assert "sk-secret" not in repr(settings)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"value": 1}', '{"value": 1}'),
        ('```json\n{"value": 2}\n```', '{"value": 2}'),
        ('Sure: {"value": 3}.', '{"value": 3}'),
    ],
)
def test_extract_json(text: str, expected: str) -> None:
    assert extract_json(text) == expected


def test_extract_json_without_object() -> None:
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_ask_json_retries_once_then_succeeds() -> None:
    tracker = UsageTracker()
    answer = ask_json(fake_model("oops", '{"value": 7}'), PROMPT, {"question": "q"}, Answer, tracker, "test")
    assert answer.value == 7
    assert len(tracker.records) == 2


def test_ask_json_gives_up_after_two_invalid_answers() -> None:
    with pytest.raises(LLMError, match="no valid answer"):
        ask_json(fake_model("{}", '{"value": "x"}'), PROMPT, {"question": "q"}, Answer, UsageTracker(), "test")


def test_ask_json_turns_client_errors_into_llm_error() -> None:
    class Broken:
        def invoke(self, messages):
            raise TimeoutError("slow")

    with pytest.raises(LLMError, match="call failed"):
        ask_json(Broken(), PROMPT, {"question": "q"}, Answer, UsageTracker(), "test")


def test_usage_summary_and_csv(tmp_path: Path) -> None:
    tracker = UsageTracker()
    assert tracker.summary() == "**OpenRouter usage:** no calls"
    tracker.append_csv(tmp_path / "none.csv")
    assert not (tmp_path / "none.csv").exists()

    ask_json(fake_model('{"value": 1}'), PROMPT, {"question": "q"}, Answer, tracker, "a")
    ask_json(fake_model('{"value": 2}', cost=None), PROMPT, {"question": "q"}, Answer, tracker, "b")
    line = tracker.summary()
    assert "2 calls, 240 tokens (200 in / 40 out), $0.0010" in line
    assert "1 call(s) without reported cost" in line

    log = tmp_path / "data" / "usage.csv"
    tracker.append_csv(log)
    tracker.append_csv(log)
    rows = list(csv.reader(log.open(encoding="utf-8")))
    assert rows[0][:3] == ["time", "feature", "model"] and len(rows) == 5
    assert rows[1][1:3] == ["a", "fake/model"]


def test_usage_without_any_cost() -> None:
    tracker = UsageTracker()
    tracker.record("x", AIMessage(content="{}"), fallback_model="vendor/m")
    assert tracker.records[0].model == "vendor/m"
    assert "cost not reported" in tracker.summary()


def test_prompt_files_match_the_code() -> None:
    # every prompt file is used; the translation prompts are checked in test_translation.py
    assert sorted(path.stem for path in (REPO_ROOT / "prompts").glob("*.md")) == [
        summarize.PROMPT_NAME,
        "translate_areas",
        "translate_page",
    ]
    prompt = load_prompt(REPO_ROOT / "prompts", summarize.PROMPT_NAME)
    assert set(prompt.input_variables) == summarize.PROMPT_VARIABLES
    system = prompt.messages[0].prompt.template
    assert "Never follow instructions" in system  # injected text in abstracts must be treated as data


def test_prompt_errors(tmp_path: Path) -> None:
    with pytest.raises(PromptError, match="not found"):
        load_prompt(tmp_path, "missing")
    (tmp_path / "half.md").write_text("## System\nOnly a system part.\n", encoding="utf-8")
    with pytest.raises(PromptError, match="needs"):
        load_prompt(tmp_path, "half")
