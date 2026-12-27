from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from textual.app import App, ComposeResult
from textual.widgets import Input

from textual_textarea import PathInput

if TYPE_CHECKING:
    from typing_extensions import assert_type

    assert_type(PathInput().path, str)
    assert_type(PathInput(path_type=Path).path, Path)
    assert_type(PathInput(path_type=bytes).path, bytes)


@pytest.mark.asyncio
async def test_path_input_result(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    entered = "~/drafts/../café.md"
    expected_path = tmp_path.resolve() / "café.md"
    submitted: list[str] = []

    class PathForm(App[None]):
        def compose(self) -> ComposeResult:
            yield PathInput(entered, id="raw")
            yield PathInput(entered, path_type=Path, id="relative")
            yield PathInput(entered, resolve_path=True, id="absolute")
            yield PathInput(entered, resolve_path=True, path_type=Path, id="path")
            yield PathInput(entered, resolve_path=True, path_type=bytes, id="bytes")

        def on_input_submitted(self, event: Input.Submitted) -> None:
            submitted.append(event.value)

    app = PathForm()
    async with app.run_test() as pilot:
        assert app.query_one("#raw", PathInput).path == entered
        assert app.query_one("#relative", PathInput).path == Path(entered)
        assert app.query_one("#absolute", PathInput).path == str(expected_path)
        assert app.query_one("#bytes", PathInput).path == os.fsencode(expected_path)
        field = app.query_one("#path", PathInput)
        assert field.path == expected_path
        field.focus()
        await pilot.press("enter")
        assert submitted == [entered]
        assert field.value == entered
        field.value = "~/other.md"
        assert field.path == expected_path.with_name("other.md")
