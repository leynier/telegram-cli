"""Shared fakes for the MCP server tests, which need the mcp extra."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Literal

from clitg.mcp_tools import CliRunner


class FakeRunner(CliRunner):
    """Record every command and return one canned response."""

    def __init__(self, response: Any = None, error: Exception | None = None) -> None:
        super().__init__("demo")
        self.response = {"ok": True, "data": {"value": 1}} if response is None else response
        self.error = error
        self.calls: list[dict[str, Any]] = []

    async def run(
        self,
        args: Sequence[str],
        *,
        stdin: str | None = None,
        output: Literal["json", "jsonl"] = "json",
        timeout_seconds: int | None = None,
    ) -> Any:
        self.calls.append(
            {"args": list(args), "stdin": stdin, "output": output, "timeout": timeout_seconds}
        )
        if self.error is not None:
            raise self.error
        return self.response
