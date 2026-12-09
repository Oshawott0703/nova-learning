"""Load NOVA's external curriculum tracks without changing the lesson renderer."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

CURRICULUM_DIR = Path(__file__).resolve().parent / "curriculum"


def load_curriculum(existing_lessons: dict[str, dict[str, Any]] | None = None) -> dict[str, dict[str, Any]]:
    """Return legacy lessons plus valid lessons from curriculum/**/*.json.

    Track files must contain: year_level, subject, and lessons.
    The schema.json file is automatically ignored because it is not a track.
    """
    combined = dict(existing_lessons or {})
    if not CURRICULUM_DIR.exists():
        return combined

    for file_path in sorted(CURRICULUM_DIR.rglob("*.json")):
        if file_path.name == "schema.json":
            continue
        try:
            track = json.loads(file_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning("Skipping curriculum file %s: %s", file_path, exc)
            continue

        year_level = str(track.get("year_level", "")).strip()
        subject = str(track.get("subject", "")).strip()
        lessons = track.get("lessons")
        if not year_level or not subject or not isinstance(lessons, list):
            logger.warning("Skipping %s: expected year_level, subject and lessons.", file_path)
            continue

        for index, raw_lesson in enumerate(lessons, start=1):
            if not isinstance(raw_lesson, dict):
                logger.warning("Skipping lesson %s in %s: not an object.", index, file_path)
                continue
            title = str(raw_lesson.get("title", "")).strip()
            required = ("goals", "sections", "example", "quiz")
            if not title or any(key not in raw_lesson for key in required):
                logger.warning("Skipping incomplete lesson %s in %s.", index, file_path)
                continue
            if title in combined:
                logger.warning("Skipping duplicate lesson title %r from %s.", title, file_path)
                continue

            lesson = dict(raw_lesson)
            lesson["subject"] = subject
            lesson["year_level"] = year_level
            lesson.setdefault("level", year_level)
            # The current lesson renderer expects answer text, not a choice index.
            for question in lesson.get("quiz", []):
                if isinstance(question, dict) and isinstance(question.get("answer"), int):
                    choices = question.get("choices", [])
                    answer_index = question["answer"]
                    if 0 <= answer_index < len(choices):
                        question["answer"] = choices[answer_index]
            combined[title] = lesson

    return combined
