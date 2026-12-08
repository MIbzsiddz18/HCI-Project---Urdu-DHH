# Study Session and Data Workflow

This guide covers the current HoH-only observational usability study using the Urdu/English smart-home simulation. It describes what the researcher does, when records are written, and the shape of the stored session and observer files.

## Study design and participant eligibility

- This is a moderated observational usability study: the researcher gives each participant the same five tasks and observes how they use the prototype. Tasks are scripted stimuli, not a comparison between randomized experimental conditions.
- Enroll adults aged 18 or older who self-identify as Hard of Hearing (HoH). Do not enroll Deaf or hearing participants in this study sample. Do not request a hearing test or medical documentation.
- Confirm the participant’s preferred communication method and agreed accommodation before beginning. The prototype offers Urdu and English text; it does not itself provide sign-language interpretation.
- Obtain the study’s approved informed consent before ticking the in-app confirmation checkbox. The checkbox is only a workflow gate and is not a consent record or signature.
- Use a participant code such as `P01`; never enter names, phone numbers, addresses, exact home/work locations, or other identifying information in the app or observer notes.

## Before each session

1. Confirm the protocol, recruitment, consent text, retention plan, and any required institutional/course approval with the supervisor.
2. Use the same device/browser setup where practical. Reset the simulated home between participants and ensure the data directory is writable.
3. Ask the participant how they prefer to receive instructions and what access accommodations help them. The demographic fields may be skipped where allowed; age must be entered as 18 or older to start.
4. Assign the next anonymous participant code. Confirm the participant self-identifies as HoH and has completed consent before starting.
5. Decide whether the app will use Groq suggestions. If `GROQ_API_KEY` is configured, the app can send task and recent interaction context to Groq when the participant chooses an action. Disclose that in the approved study information. If external processing is not approved, unset the key and confirm the local fallback is used before recruitment.

## During the session

1. Start the app from the project root with `python -m app.main` and open the local Gradio URL.
2. Enter the participant code and demographic/accessibility fields, confirm completed consent, and start the session.
3. Let the participant explore as described in [the study protocol](../study/protocol.md). Give the five task prompts in the displayed order. Do not suggest which button to choose; provide only neutral navigation help when needed.
4. Observe behavior such as first action, hesitation, repeated taps, backtracking, missed prompts, help requests, language/label issues, and privacy/trust reactions. Avoid interpreting behavior as a deficit. Record short de-identified notes only.
5. After all tasks, enter the SUS/adjective/NPS responses and interview notes in the app questionnaire. Entries save automatically when changed.
6. Select **Save and finish session**. If a participant stops early, use **Reset session and home**; the session is retained with status `reset`, not deleted.
7. After the app session has been saved, enter observer notes using the separate tool below. The observer file is linked to the session by `session_id` and participant code.

The session is observational: the researcher uses a consistent task script and records behavior. A small convenience sample supports formative usability findings, not claims about all HoH people or statistical effectiveness.

## Observer input and storage

Run from the project root, replacing the placeholder with the saved session JSON path:

```powershell
python study\observer_log.py --session data\raw\sessions\<session_id>.json
```

The observer tool checks that the linked session is marked `Hard of Hearing (HoH) — self-identified`, then asks session-level and per-task questions. Blank answers are allowed. Each answer is atomically saved immediately. If entry is interrupted, the file keeps answers already entered; rerunning starts from the first question, and every response (including a blank response) replaces that field. Re-enter earlier answers that should be retained. This rerun behavior is a known limitation: blank responses can clear previously saved answers. The file is written to:

```text
data/raw/observer_notes/<session_id>.json
```

Observer notes should describe directly observed actions and use short de-identified paraphrases. Do not record participant names, exact addresses, contact details, or unnecessary sensitive information. `data/raw/observer_notes/` is excluded by `.gitignore`.

### Observer JSON structure

```json
{
  "schema_version": 1,
  "session_id": "<matches the app session>",
  "participant_id": "P01",
  "synthetic_demo_only": false,
  "observer_notes_updated_at": "<ISO-8601 timestamp>",
  "session_observations": {
    "environment": "Room/device setup and interruptions",
    "communication_accommodation": "Communication/access accommodations used",
    "first_interaction": "First action, hesitation, or uncertainty",
    "navigation_pattern": "Repeated taps, backtracking, exploration, or dead ends",
    "language_or_label_issue": "Observed Urdu/English wording or instruction issue",
    "visual_access_issue": "Observed text-size, contrast, layout, or visual-attention issue",
    "help_requests": "Requests for help and neutral help provided",
    "privacy_or_trust_reaction": "Observed comments or behavior about privacy, AI, or trust",
    "notable_quote_or_paraphrase": "Short de-identified participant wording/paraphrase",
    "observer_summary": "Most important usability observations"
  },
  "task_observations": {
    "weather_lahore": {
      "task_status_in_app": "complete",
      "observed_at": "<ISO-8601 timestamp>",
      "noticed_prompt": "yes, no, unclear, or blank",
      "first_action_seconds": 4.5,
      "hesitation_or_backtracking": "Observed behavior or blank",
      "help_given": "Help provided or blank",
      "language_or_access_barrier": "Observed barrier or blank",
      "participant_strategy": "How the participant attempted/completed the task"
    }
  }
}
```

The five task keys are `weather_lahore`, `tea_timer_5`, `light_blue`, `biryani_recipe`, and `fajr_reminder`. `first_action_seconds` is an observer estimate, not an app-measured latency. The app’s task latency is stored separately in the participant session.

## Where the app stores session data

The app writes locally; it does not provide a central server database. The session is first saved at start and is updated after interaction events, task changes, and questionnaire edits. Writes use an atomic temporary-file replacement. Each save also rebuilds the two summary CSV exports from the session JSON files found in `data/raw/sessions/`.

```text
data/raw/
├── sessions/<session_id>.json       # full session, events, tasks, questionnaire, notes
├── session_log.csv                  # one summary row per session
├── task_log.csv                     # one row per task per session
└── observer_notes/<session_id>.json # separate researcher observation notes
```

`session_id` is a random UUID generated by the app. `participant_id` is the researcher-assigned anonymous code. The app JSON is the detailed source record; CSVs are derived exports and are regenerated on saves. Preserve both the JSON and CSV exports in the approved secure storage location. Do not rely on browser/app state as a backup.

### Session JSON structure

The full session record has these top-level fields:

- `schema_version`: record format version.
- `session_id`, `participant_id`: random record ID and anonymous participant code.
- `condition`: currently `llm_touch`.
- `status`: `in_progress`, `complete`, or `reset`.
- `started_at`, `ended_at`: UTC ISO-8601 timestamps.
- `demographics`: age, gender, self-identified HoH eligibility, hearing device, language background, prior voice-assistant experience/frequency, accessibility needs, and the consent workflow checkbox value.
- `tasks`: one object for each of the five fixed tasks.
- `events`: timestamped interaction/event history.
- `questionnaire`: SUS item map, adjective score, and NPS score.
- `interview_responses`: five short-answer fields.
- `session_notes`: general researcher note from the app form.

Each task object contains `task_id`, `task_order`, English and Urdu task goals, `expected_command`, `status`, start/end timestamps, app-measured `latency_seconds`, selected action/suggestion, executed command, and LLM backend/model/latency/fallback/error metadata. Task status is `not_started`, `in_progress`, `complete`, `failed`, or `incomplete`.

Events have `timestamp`, `event`, and `details`. Event names include session/task start and end, selected action, generated suggestions, selected suggestion, task completion/failure, questionnaire updates, and resets. Details may contain generated suggestions and technical backend status. Review the event payload before sharing a JSON record outside the research team.

The example [sample session JSON](../study/sample_session_output.json) and [sample observer JSON](../study/sample_observer_input.json) are fictional, marked synthetic, and are not research results. The sample has `consent_confirmed: false` because it does not represent a real consent process.

For dashboard development, [data/demo_dashboard_10/](../data/demo_dashboard_10/README.txt) contains ten linked synthetic session records, task rows, and observer sidecars. Every file carries a demo-only marker. Keep that directory separate from `data/raw/` and do not combine its rows with actual study results.

## CSV exports

- `session_log.csv`: session identifiers/status/timing, demographic fields, number and rate of completed tasks, mean completed-task latency, `q1`–`q10`, computed SUS score when all items are complete, adjective/NPS scores, interview fields, and app session notes.
- `task_log.csv`: session/participant/condition IDs plus each task’s goals, order, status, timestamps, latency, action/suggestion/command, and model/fallback/error metadata.

CSV fields are analysis conveniences, not a replacement for the full JSON event history or observer sidecar. SUS score is blank until all ten items have valid responses.

## Data handling and limitations

- Keep participant files in supervisor-approved private storage with access limited to the research team; follow the approved retention and deletion schedule.
- The app does not encrypt local files. Protect the study device and storage, and do not sync them to personal cloud accounts.
- The app’s consent checkbox is not consent documentation. Keep signed/recorded consent separately, if applicable, with access controls approved for the study.
- The observer sidecar is deliberately separate from the session JSON so researchers can distinguish observed behavior from app-measured events and participant survey answers.
- The session schema stores the participant’s selected hearing device and accessibility/language information. Treat these as sensitive study data even though the app does not ask for names.
- Current repository history already contains files under `data/raw/` (including session JSON/CSV exports). The new observer sidecars are ignored, but ignore rules do not remove files already tracked by Git. Do not add new session exports to commits; the existing tracked exports need a separate data-handling decision before repository cleanup.

## Session close checklist

- [ ] Session has `complete` or `reset` status and a matching JSON file exists.
- [ ] The session appears in the current CSV exports.
- [ ] Observer notes were saved to `observer_notes/<session_id>.json`, or the reason they are absent is documented.
- [ ] CSV, session JSON, and observer sidecar are copied to approved secure storage.
- [ ] No names/contact details/exact locations were entered in the app or observer file.
- [ ] Participant data files have not been staged or committed to Git.
