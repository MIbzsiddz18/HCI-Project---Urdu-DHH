# Urdu LLM-Assisted Touch Interface for HoH Users

**A replication & cultural adaptation of DeVries et al. (CHI 2026) for Pakistani Urdu-speaking Hard of Hearing users.**

## Overview

This project builds a Gradio web app that simulates a smart home assistant interface for Pakistani Urdu-speaking Hard of Hearing users. The app uses bilingual action buttons, Groq-generated Urdu suggestions when configured, and a simulated smart home.

### What This Project Is

- **Bilingual touch interface** — Participants use large Urdu and English buttons instead of typing or speaking.
- **Groq suggestions** — Contextual Urdu command suggestions are generated for each assigned task. If Groq is unavailable, the app uses the localized task text as a safe fallback.
- **Simulated smart home** — Light state, timer, calendar, weather, and recipe are tracked in-app; no real IoT hardware required.
- **Culturally localized tasks** — Lahore weather, tea timer, biryani recipe, Fajr reminder.
- **Bilingual questionnaires** — SUS, Adjective Scale, and NPS in Urdu + English.
- **HoH-only study sample** — Enrolls adults who self-identify as Hard of Hearing; Deaf and hearing participants are out of scope for this study.
- **Observed usability sessions** — The researcher records structured behavior notes separately from the app’s interaction/session record.

### What This Project Is NOT

- No voice input / speech recognition (documented as limitation).
- No real Amazon Echo Show or Philips Hue hardware (simulated in-app).
- No Wizard-of-Oz condition (future work).
- No large-scale statistical power (pilot study, N=5–8).

## Quick Start

### Run the Gradio study app

Install the dependencies and start the app from the repository root:

```powershell
python -m pip install -r requirements.txt
python -m app.main
```

Open the local URL printed by Gradio. If using a virtual environment, activate it before installing requirements and starting the app. Add `GROQ_API_KEY` and `GROQ_MODEL` to `.env` to enable generated suggestions. The app does not call Groq at startup; it makes a request when a participant chooses an action during a task. Groq usage may be billable depending on the account tier and model.

## Study sessions and saved data

Use a participant code rather than a participant name. Confirm consent before starting a session. The app presents the five planned tasks in order, measures task latency, records chosen actions and suggestions, and stores task outcomes. Questionnaire and interview fields save as they are entered. Use **Reset session and home** between participants; an unfinished session is retained with a reset status.

The app writes de-identified data locally under `data/raw/`:

- `session_log.csv` — demographics, SUS item responses and score, adjective rating, NPS, interview notes, task completion rate, and mean latency.
- `task_log.csv` — one row per planned task, including status, latency, selected action, suggestion, and model/fallback status.
- `sessions/<session_id>.json` — full event history and all captured fields.
- `observer_notes/<session_id>.json` — separate structured observation notes linked by session and participant code. Create or update these after the session with:

```powershell
python study\observer_log.py --session data\raw\sessions\<session_id>.json
```

The observer tool asks session-level and per-task questions. Blank answers are allowed; do not enter names or other identifying details. The schema and a fictional example are in `study/observer_log.py` and `study/sample_observer_input.json`.

`study/sample_session_output.json` is a synthetic example of the app’s session JSON. It is not participant data.

For dashboard testing with 10 fully synthetic sessions plus observer records, use [data/demo_dashboard_10/README.txt](data/demo_dashboard_10/README.txt). Keep this dataset separate from `data/raw/`.

For a detailed session checklist, storage timing, field definitions, sample JSON structure, and data handling guidance, see [docs/DATA_WORKFLOW.md](docs/DATA_WORKFLOW.md).

Observer sidecars are ignored by Git. Keep all session data backed up securely and do not enter identifiable participant information. The app does not record audio; audio recordings, if consented to, remain managed separately by the research team.

Run analyses after collecting data:

```powershell
python analysis\sus_scores.py data\raw\session_log.csv
python analysis\latency_analysis.py data\raw\task_log.csv
```
