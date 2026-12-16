"""The language model: one factory for every client, JSON answers, and usage tracking.

All calls go through OpenRouter (https://openrouter.ai) with LangChain's OpenAI-compatible client. OpenRouter reports
the exact cost of each call because the request asks for ``usage: {include: true}``.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, SecretStr, ValidationError

from mr_hub.core.config import OPENROUTER_URL, SITE_URL, Settings

MAX_ATTEMPTS = 2


class LLMError(RuntimeError):
    """The language model is not configured, failed, or gave an unusable answer."""


def make_chat_model(settings: Settings, model: str) -> BaseChatModel:
    """Create a chat model on OpenRouter. The only place where clients are created.

    Raises:
        LLMError: If ``OPENROUTER_API_KEY`` is not set.
    """
    if not settings.openrouter_api_key:
        raise LLMError("OPENROUTER_API_KEY is not set (add it to .env, or as a GitHub Actions secret)")
    from langchain_openai import ChatOpenAI  # imported here so commands without an LLM start fast

    return ChatOpenAI(
        model=model,
        base_url=OPENROUTER_URL,
        api_key=SecretStr(settings.openrouter_api_key),
        temperature=0.2,
        timeout=120,
        max_retries=2,
        extra_body={"usage": {"include": True}},
        default_headers={"HTTP-Referer": SITE_URL, "X-Title": "MR-HUB website"},
    )


@dataclass
class UsageRecord:
    """One language-model call."""

    feature: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: float | None


@dataclass
class UsageTracker:
    """Collects the usage of every call, for the report and the local CSV log."""

    records: list[UsageRecord] = field(default_factory=list)

    def record(self, feature: str, message: AIMessage, fallback_model: str = "") -> UsageRecord:
        """Record the usage reported with ``message``."""
        usage = message.usage_metadata or {}
        token_usage = (message.response_metadata or {}).get("token_usage") or {}
        cost = token_usage.get("cost")
        record = UsageRecord(
            feature=feature,
            model=(message.response_metadata or {}).get("model_name") or fallback_model,
            input_tokens=int(usage.get("input_tokens", 0)),
            output_tokens=int(usage.get("output_tokens", 0)),
            cost=float(cost) if cost is not None else None,
        )
        self.records.append(record)
        return record

    def summary(self) -> str:
        """One line for reports and the CHANGELOG, naming its source."""
        if not self.records:
            return "**OpenRouter usage:** no calls"
        tokens_in = sum(r.input_tokens for r in self.records)
        tokens_out = sum(r.output_tokens for r in self.records)
        costs = [r.cost for r in self.records if r.cost is not None]
        cost = f"${sum(costs):.4f}" if costs else "cost not reported"
        missing = len(self.records) - len(costs)
        note = f"; {missing} call(s) without reported cost" if costs and missing else ""
        return (
            f"**OpenRouter usage:** {len(self.records)} calls, {tokens_in + tokens_out:,} tokens "
            f"({tokens_in:,} in / {tokens_out:,} out), {cost} (source: OpenRouter responses{note})"
        )

    def append_csv(self, path: Path) -> None:
        """Append the records to a CSV log (created with a header if needed)."""
        if not self.records:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            if new:
                writer.writerow(["time", "feature", "model", "input_tokens", "output_tokens", "cost_usd"])
            now = datetime.now(UTC).isoformat(timespec="seconds")
            for r in self.records:
                writer.writerow([now, r.feature, r.model, r.input_tokens, r.output_tokens, r.cost])


def extract_json(text: str) -> str:
    """Return the JSON object in a model answer, without code fences or surrounding prose."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object in the answer")
    return text[start : end + 1]


def ask_json[ModelT: BaseModel](
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    variables: dict[str, Any],
    schema: type[ModelT],
    tracker: UsageTracker,
    feature: str,
) -> ModelT:
    """Ask the model and parse its answer into ``schema``; retries once on an invalid answer.

    Raises:
        LLMError: If the call fails or both answers are invalid.
    """
    messages = prompt.format_messages(**variables)
    problem = ""
    for _ in range(MAX_ATTEMPTS):
        try:
            answer = model.invoke(messages)
        except Exception as error:  # boundary: any client/network error becomes a message for the report
            raise LLMError(f"{feature}: the language model call failed: {error}") from error
        tracker.record(feature, answer, getattr(model, "model_name", ""))
        content = answer.content if isinstance(answer.content, str) else json.dumps(answer.content)
        try:
            return schema.model_validate_json(extract_json(content))
        except (ValueError, ValidationError) as error:
            problem = str(error)
    raise LLMError(f"{feature}: the language model gave no valid answer ({problem[:200]})")
