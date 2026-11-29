# ListenBench status

## Local web interface update

- Studio home now opens at `/ui/`, with a distinct ListenBench identity,
  bright hero, rounded controls, responsive discovery panel and clear navigation.
- Listen Notes API key setup is on the home screen. Search results connect to
  the existing add-feed API; the existing library moved to `/ui/library`.
- Production frontend compilation and the local HTTP liveness check pass.
- A live Listen Notes request still requires an operator-provided API key.
- Content-policy rule persistence, review/approval UI and independent export
  profiles are unfinished. The earlier standalone packaging success verified
  startup only; it was not evidence those product features were complete.

## Phase 0 audit

- Base: MinusPod repository cloned from `https://github.com/ttlequals0/minuspod.git`.
- Starting commit: `a779986d358a876c67a3cbe0baeeebc34827c059`.
- Upstream history and MIT license are preserved; upstream remains the `origin` remote.
- Upstream structure verified: Flask/Python backend in `src/`, React/Vite frontend in `frontend/`, a large `tests/` suite, persistent queue, FFmpeg processing, transcript generation, ad review, fingerprints/patterns, and API/OpenAPI files.
- Handoff requirements are treated as product direction. Exact module boundaries are being taken from the checkout, not from the research report.

## Baseline evidence

- Python: `3.12.14`; `pytest` is not installed in the environment, so Python tests are currently blocked pending test tooling.
- Node: `v24.22.3`; `npm ci --no-audit --no-fund` completed in `frontend/` using `/tmp/listenbench-npm-cache`.
- Frontend baseline: `npm test -- --maxWorkers=1 --reporter=dot` is running. The initial unconstrained run made no progress for several minutes; single-worker mode is being used to avoid an environment concurrency issue.
- Implemented the first ListenBench behavior slice: `mute` is now a distinct segment action accepted by backend configuration and frontend action controls. The renderer creates silence from the original source span, preserving exact source-time duration; `remove` still shortens the episode and `beep` remains replacement audio.
- Added `content_policy.py` and `POST /api/v1/content-policy/screen`: deterministic literal/regex rules scan cached timestamped transcript segments, return independent policy flags, and explicitly report that transcription was reused. Only caller-approved `mute` flags become renderer edits.
- Added Listen Notes as a server-side podcast discovery provider. Settings now accepts a Listen Notes API key, search calls `listen-api.listennotes.com`, maps results to the existing RSS subscription flow, and never exposes the key to the frontend. Existing iTunes and PodcastIndex providers remain available.
- Applied the first visual polish pass: brighter light-first default surfaces, blue-teal primary accent, softer borders, larger corner radii, rounded elevated buttons, and rounded shadowed form fields. Frontend production build passes.
- Added a true standalone Windows packaging path under `packaging/windows/`: PyInstaller spec, Waitress launcher, bundled FFmpeg/FFprobe acquisition, PowerShell build script, Windows smoke test, and GitHub Actions artifact workflow. The current Linux workspace cannot execute the Windows binary; the Windows runner is the verification path.

## Product invariants carried forward

- Preserve original audio and source-time edit decisions.
- Advertisements are cut by default.
- Confirmed profanity is muted with equal-duration silence by default, never silently converted to a cut.
- Censor gaps must survive silence trimming.
- Reuse cached transcripts and analyses when changing rules, exports, EQ, or destinations.
- Keep external publishing approval-gated and use dry runs/mocks until explicitly authorized.

## Next implementation target

Next: verify the Listen Notes flow with an operator-supplied key, then persist policy rules/flags and add review/approval UI, followed by independent export profiles and ZIP packaging.
