"""Collect observer notes separately from the participant session record.

Usage from the project root:
    python study/observer_log.py --session data/raw/sessions/<session_id>.json

Observer files are de-identified sidecars under data/raw/observer_notes/.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "raw" / "observer_notes"

SESSION_QUESTIONS = [
    ("environment", "Describe the room/device setup and any interruptions."),
    ("communication_accommodation", "What communication or access accommodations were used?"),
    ("first_interaction", "What did the participant do first? Note any hesitation or uncertainty."),
    ("navigation_pattern", "What navigation pattern, repeated taps, backtracking, or exploration did you observe?"),
    ("language_or_label_issue", "Were any Urdu/English labels or instructions difficult to interpret? Describe what you observed."),
    ("visual_access_issue", "Did text size, contrast, layout, or visual attention create any observed barrier?"),
    ("help_requests", "Did the participant request help? Record when and what neutral help was given."),
    ("privacy_or_trust_reaction", "What comments or behavior related to privacy, AI suggestions, or trust did you observe?"),
    ("notable_quote_or_paraphrase", "Record a short de-identified quote or paraphrase (do not include names or identifying details)."),
    ("observer_summary", "What are the most important usability observations from this session?"),
]

TASK_QUESTIONS = [
    ("noticed_prompt", "Did the participant notice/read the task prompt without help? (yes/no/unclear)"),
    ("first_action_seconds", "Approximate seconds from task display to first action (leave blank if not observed).", "number"),
    ("hesitation_or_backtracking", "Describe hesitation, repeated taps, backtracking, or dead ends."),
    ("help_given", "Was help given? If yes, note the neutral prompt used."),
    ("language_or_access_barrier", "Was a wording, visual, or interaction barrier observed? Describe it."),
    ("participant_strategy", "What approach did the participant use to complete or attempt the task?"),
]


def ask(label: str, numeric: bool = False) -> str | float | None:
    while True:
        value = input(f"{label}\n> ").strip()
        if not numeric or not value:
            return value or None
        try:
            return float(value)
        except ValueError:
            print("Enter a number of seconds, or leave blank.")


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False,
                                         dir=path.parent, prefix=f".{path.stem}.", suffix=".tmp") as stream:
            temporary = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temporary.replace(path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Enter observer notes for a saved HoH usability session.")
    parser.add_argument("--session", required=True, help="Path to the app's session JSON file")
    args = parser.parse_args()
    session_path = Path(args.session)
    if not session_path.is_absolute():
        session_path = (ROOT / session_path).resolve()
    if not session_path.is_file():
        parser.error(f"Session JSON not found: {session_path}")
    session = json.loads(session_path.read_text(encoding="utf-8"))
    demographics = session.get("demographics", {})
    if demographics.get("hearing_status") != "Hard of Hearing (HoH) — self-identified":
        parser.error("Observer notes are enabled only for sessions marked HoH self-identified.")

    target = OUTPUT_DIR / f"{session['session_id']}.json"
    existing = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    payload = {
        "schema_version": 1,
        "session_id": session["session_id"],
        "participant_id": session.get("participant_id"),
        "synthetic_demo_only": bool(session.get("synthetic_demo_only", False)),
        "observer_notes_updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session_observations": existing.get("session_observations", {}),
        "task_observations": existing.get("task_observations", {}),
    }

    print(f"Observer input for {payload['participant_id']} ({payload['session_id']}).")
    print("Leave any answer blank if it was not observed. Do not enter names or identifying details.\n")
    atomic_json(target, payload)
    for key, question in SESSION_QUESTIONS:
        payload["session_observations"][key] = ask(question)
        payload["observer_notes_updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        atomic_json(target, payload)

    for task in session.get("tasks", []):
        task_id = task["task_id"]
        print(f"\nTask {task.get('task_order')}: {task.get('task_goal_english', task_id)}")
        observation = payload["task_observations"].setdefault(task_id, {})
        observation["task_status_in_app"] = task.get("status")
        observation["observed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for item in TASK_QUESTIONS:
            key, question, *kind = item
            observation[key] = ask(question, numeric=bool(kind and kind[0] == "number"))
            payload["observer_notes_updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            atomic_json(target, payload)

    atomic_json(target, payload)
    print(f"Saved observer notes: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
