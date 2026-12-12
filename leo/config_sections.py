"""Config sections for the server, graph, conversation, approval, storage, embedder, agents and tracing.

Loaded by leo/config.py; relative paths start at the project folder.
"""

from datetime import time
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from leo.config_base import Strict
from leo.paths import PROJECT_ROOT


class ServerConfig(Strict):
    """Where the API listens and how devices log in."""

    host: str
    port: int = Field(gt=0, lt=65536)
    auth: Literal["device_tokens"]


class GraphConfig(Strict):
    """Limits for the LangGraph agent loop."""

    max_hops: int = Field(ge=1)


class ConversationConfig(Strict):
    """One conversation thread and its rolling summary (M2.4)."""

    thread_id: str = Field(min_length=1)  # the CLI's default thread
    summarize_after: int = Field(ge=2)    # more messages than this: summarize the older ones
    keep_messages: int = Field(ge=2)      # the last messages kept as they are
    summary_max_lines: int = Field(ge=1)  # summary lines kept; the oldest drop above this
    summary_retry: bool                   # retry a summary with a problem once before removing

    # Keeping must leave something to summarize.
    @model_validator(mode="after")
    def keep_fewer_than_limit(self):
        if self.keep_messages >= self.summarize_after:
            raise ValueError("keep_messages must be smaller than summarize_after")
        return self


class ApprovalConfig(Strict):
    """How long a pending action waits for its answer (follow-up to M2.5)."""

    expiry_minutes: int = Field(ge=1)  # an answer after this runs nothing


class RemindersConfig(Strict):
    """The reminder scheduler (M2.7): how a reminder is shown, and when it is late."""

    notifier: Literal["windows", "mock"]  # a Windows toast, or the mock that only logs
    late_after_seconds: int = Field(ge=1)  # fired later than this after due: marked late


class BirthdaysConfig(Strict):
    """Birthday reminders (M2.9): the day before at eve_time, on the day at day_time (IST)."""

    eve_time: time
    day_time: time


class PushConfig(Strict):
    """Phone push through ntfy (M2.8): the server, the text sent, and when to hand pushes over."""

    ntfy_url: str
    privacy: Literal["full", "generic"]  # full: the reminder text; generic: no reminder words
    ahead_days: int = Field(ge=1, le=3)  # ntfy's delayed messages go at most 3 days ahead
    min_delay_seconds: int = Field(ge=10)  # ntfy's shortest delay
    sync_minutes: int = Field(ge=1)
    timeout_seconds: float = Field(gt=0)


class StorageConfig(Strict):
    """Where Leo's SQLite file lives. A relative path is under the project folder."""

    db_path: Path

    # The database path as an absolute path (relative paths start at the project folder).
    def resolved_db_path(self) -> Path:
        return self.db_path if self.db_path.is_absolute() else PROJECT_ROOT / self.db_path


class EmbedderConfig(Strict):
    """The shared e5 embedder (section 8.1). CPU only: the GPU is kept for Ollama."""

    model: str
    device: Literal["cpu"]
    dimension: int = Field(gt=0)
    cache_dir: Path
    query_prefix: str
    passage_prefix: str
    cache_size: int = Field(ge=1)

    # The model cache folder as an absolute path (relative paths start at the project folder).
    def resolved_cache_dir(self) -> Path:
        return self.cache_dir if self.cache_dir.is_absolute() else PROJECT_ROOT / self.cache_dir


class AgentConfig(Strict):
    """Limits for one specialist agent run."""

    max_steps: int = Field(ge=1)


class TracingConfig(Strict):
    """Langfuse tracing. Without include_text, traces hold no message text."""

    include_text: bool = False
    timeout_s: int = Field(default=5, ge=1)
    checks: bool = True            # check scripts send traces too, tagged env:check (evals/check_tracing.py)


class MemoryConfig(Strict):
    """Long-term memory (M2.3, M2.3b): how many memories are searched and given as hints."""

    search_k: int = Field(ge=1)          # nearest memories looked at per message
    recall_k: int = Field(ge=1)          # this many nearest become hints (personal questions)
    candidate_subjects: int = Field(ge=1)  # nearby subjects shown to the extraction step
