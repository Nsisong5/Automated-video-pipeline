# Module 9 — wan-video Notebook Adapter & Per-Production Model Routing

Prepared by: Claude (Technical Specification Engineer)
For: Gemini CLI (Implementation) | Human Project Owner: Wilfred Jasper
Depends on: Module 1 (application boundary), Module 5 (canonical artifact), Module 6 (Production/Scene orchestration), Module 7 (chaining/assembly), Module 8 (reference assets & job schema)

**Execution order:** run Module 10 (single production folder) **before** this module. Never run chunks of the two modules in parallel: both touch `KaggleComputeAdapter` and the production use cases.

---

## 0. How to use this document

- Read `AI_state/SESSION_HANDOFF.md` first.
- Execute **one chunk at a time**. After each chunk: run the tests, update `AI_state/*`, report, then **STOP and wait for approval**. Never start the next chunk on your own.
- Tests are written in the same chunk as the code. `AI_state/*` is updated in the same chunk as the code.
- If anything you find contradicts this document, stop and report the conflict. Do not guess.
- Paths in this document come from the specs. The real repository may differ (for example the generation adapter lives at `infrastructure/generation/ltx25/adapter.py`). Use the real paths, and say so in your report.
- Do not claim a manual check passed unless it was actually run.

---

## 1. Purpose

The backend currently drives exactly one Kaggle notebook: `ltx-video`. A second notebook, `wan-video`, now exists. It has the **same workflow** and consumes the **same `jobs.json` format** as `ltx-video`. The only difference is the notebook's name.

This module adds:

1. A second generation adapter, backed by the `wan-video` notebook.
2. A way for the request to say which model should run it: a new optional top-level field `model` in the production schema.
3. Routing: `"model": "wan-video"` goes to the wan-video notebook. If `model` is absent, the request goes to `ltx-video`, exactly as it does today.

**Scope boundary:** no notebook changes, no new workflow, no new data format, no change to the content of `jobs.json`, no change to chaining, assembly, reference assets or canonical artifact retrieval. A request that does not mention `model` must behave byte-for-byte as it does today.

---

## 2. Which existing modules this touches

| Existing module | What it owns | What changes here |
|---|---|---|
| Module 6 — `Production` domain, `CreateProduction` / `StartProduction` / `GetProductionStatus`, startup reconciliation | Production model and orchestration | `Production` gains `video_model`; every use case resolves the generation port **from the production**, not from a single injected port |
| Module 8 — `POST /productions` schema | API input schema | One new optional top-level field `model`. Unknown-field rejection (D5 of Module 8) still applies to everything else |
| Module 1 — generation adapter (`ltx25`) | Request → notebook job translation | Translation logic is extracted into a shared implementation; the ltx adapter becomes a thin user of it. **No behaviour change** |
| Module 1/4/5 — `KaggleComputeAdapter`, `accounts.py` | Talking to Kaggle, account rotation | Adapter takes the notebook name as a constructor parameter. Account pool is shared across notebooks |
| Module 1 — composition root, `config.py` | Wiring | Builds two compute adapters, two generation adapters, one registry |
| Module 5 / 7 | Canonical artifact, chaining, assembly | **Not changed** |

Dependency rules still apply: `domain/` is standard library only; `application/` never imports `infrastructure/`; `api/` never imports concrete adapters; only generation adapters know the notebook JSON shape; only the Kaggle adapter knows Kaggle.

---

## 3. Contracts

### 3.1 API addition (`POST /productions`)

New top-level field, sibling of `reference_assets` and `jobs`:

| Field | Required | Notes |
|---|---|---|
| `model` | no | string. Absent → default model (`ltx-video`). Present → must be exactly one of the registered model keys. Today: `"ltx-video"`, `"wan-video"`. Case-sensitive. `null`, empty string, non-strings and unregistered values are validation errors |

Everything else in Module 8 §3.1 is unchanged. Full example in Appendix A.

### 3.2 Notebook-facing `jobs.json`

**Unchanged.** `model` is a routing instruction for our backend. It is **never** written into `jobs.json` and the notebooks never see it. The `jobs.json` produced for a given production is identical whether it goes to `ltx-video` or `wan-video`.

### 3.3 Decisions already made (do not re-debate; report if one is unworkable)

- **D1. Selection is per production, not per job.** One production is submitted as one batch, which becomes one `jobs.json`, which is consumed by one notebook run. Reference assets and `chain_from_previous` are resolved inside that single run, so a production cannot span two notebooks. Mixing models inside a production is explicitly deferred.
- **D2. Names.** The API field is `model`. Inside the codebase (domain, DTOs, registry) it is called `video_model`, because "model" is already overloaded here (domain models, Pydantic models). The router/schema layer does the one-line mapping. Registered keys: `ltx-video`, `wan-video`.
- **D3. Default.** Absent `model` → `ltx-video`, taken from config (`DEFAULT_VIDEO_MODEL`, default value `ltx-video`). The resolved key is what gets stored.
- **D4. The resolved key is persisted on the `Production` and is never `None`.** All later calls for that production (start, status polling, resumption after restart) route by the **stored** key, never by the current default. Changing the default later must never re-route an in-flight production.
- **D5. Old persisted productions** have no `video_model`. They load as `"ltx-video"`. That literal is a historical fact (every old production was generated by ltx), so it is a documented constant inside the persistence deserialiser, not a config value.
- **D6. `VideoGenerationRequest.provider_preference` is not reused.** It is a per-request hint with different semantics. Do not overload it.
- **D7. One adapter per notebook, one shared implementation.** The translation logic is identical, so it must not be copy-pasted. Extract it; each adapter is a thin specialisation.
- **D8. Two `KaggleComputeAdapter` instances** that differ only in notebook name, sharing **one account pool** (see Chunk 4 for why).
- **D9. Single-video endpoints** (`POST /video-generations` and friends) stay wired to the default model and are not touched.
- **D10. Only the notebook name may vary.** If inspection shows that anything else must differ between the two notebooks (a dataset slug, a metadata field, a source file), **STOP and report**. Do not invent a per-model configuration system.
- **D11. The wan-video notebook itself is out of scope.** Do not create, edit or version its source. If Chunk 0 shows the run flow pushes notebook source from the repository (rather than pulling and patching the live notebook), STOP and ask the owner to supply the wan-video source.

---

## 4. Global rules for every chunk

- Never put business logic in route functions.
- Never let `domain/` or `application/` import `infrastructure/`, `fastapi`, `kaggle` or `gradio`.
- Never hardcode account names, channel values or notebook names outside `config.py`. The strings `ltx-video` / `wan-video` appear only in: `config.py` defaults, the composition root's registration lines, the persistence legacy constant (D5), tests, fixtures and docs.
- Never branch on the model key anywhere except the registry lookup. No `if model == "wan-video"`.
- Do not change the notebooks or `notebook_source/`.
- Do not change submission, polling, retry or error-handling behaviour. The Module 1 rule stands: only an explicit provider-reported failure may cause `FAILED`; a network error is never a failure.
- A request with no `model` must behave exactly as today. Existing tests must pass **unmodified**. If an existing test must be edited to pass, STOP and report why.
- No real Kaggle runs in any automated test.

---

## 5. Implementation chunks

### CHUNK 0 — Inspect and map (READ-ONLY, no code changes)

**Objective:** find every place that knows about "ltx-video" and every place a single generation port is assumed.
**Preconditions:** none.
**Instructions:**
1. Search code, config, tests, docs, `notebook_source/`, scripts and metadata for `ltx-video`, `ltx_video`, `ltx25` and `ltx`. Report each hit as `file:line` and classify it: (a) notebook identity (slug, title, kernel-metadata id), (b) job-request dataset name, (c) log/display text, (d) test fixture, (e) other.
2. Report exactly how the Kaggle notebook slug is built per account, how the job-request dataset is named, and whether datasets and notebooks exist per account.
3. Report whether a triggered run **pulls** the live notebook and patches its metadata, or **pushes** source from `notebook_source/`. (Decides D11.)
4. Report how `accounts.py` persists which account owns an in-flight run: is that keyed by notebook, or global per account?
5. Report the composition root: where the generation adapter and compute adapter are built, how `GENERATION_PROVIDER` is used today, and the naming style in `config.py`.
6. Report real paths and signatures for: `VideoGenerationPort`, the generation adapter class and its `get_capabilities()`, `CreateProduction`, `StartProduction`, `GetProductionStatus` (the tick), the startup reconciliation routine, `Production`, the production repository serialiser, the `POST /productions` schema and router, and the error-mapping module.
7. List every place a use case holds or calls a `VideoGenerationPort`. This is the full set of call sites that must start resolving the port from the production.
8. Report what the provider job reference / `external_ref` stored on a scene or job contains today, and whether it identifies the notebook.
9. Reproduce the "before" behaviour: POST the Appendix A payload to the running `POST /productions` and record the exact status and body. Expected today: rejected as an unknown field `model`. This confirms the schema is the gate.
10. Run the full test suite and report the baseline.
**Tests:** none. **Docs:** none.
**Completion criteria:** a written report with real paths, signatures and output. **Continue to the next chunk**

---

### CHUNK 1 — Domain and persistence

**Objective:** a production knows which model it belongs to, and old data still loads.
**Preconditions:** Chunk 0 approved.
**Files:** the domain package (`domain/production.py` or real equivalent), the production repository adapter and its (de)serialisation.
**Instructions:**
1. Add `video_model: str` to `Production`. The domain validates only "non-empty string". It does not know which keys are registered; that is an application concern.
2. Serialise and deserialise it. Records saved before this change load with `video_model = "ltx-video"` (D5). No migration script, no rewriting of stored data.
3. Reuse the existing persistence technology.
**Constraints:** no third-party imports in `domain/`; do not change existing field meanings.
**Tests:** valid and invalid `video_model`; a record in the old format loads as `ltx-video`; a full round-trip with `wan-video`; the shared contract suite and restart-simulation test still pass.
**Documentation:** `docs/domain-model.md`; `AI_state/ARCHITECTURE_STATE.md`, `PROGRESS.md`.
**Completion criteria:** old and new records round-trip; architecture test shows zero external imports in `domain/`. **Continue to the next chunk.**

---

### CHUNK 2 — Application layer: model registry and routing

**Objective:** use cases route each production to the right generation port.
**Preconditions:** Chunk 1.
**Files:** `application/` (a new small module, e.g. `application/video_models.py`), `application/dto.py`, `application/use_cases.py`, the fake generation provider.
**Instructions:**
1. Add a plain class `VideoModelRegistry` (no infrastructure imports, not a Protocol). Constructor takes a mapping `key → VideoGenerationPort` and a default key. It validates that the default is registered. Methods: `resolve(key: str | None) -> VideoGenerationPort` (None means default), `resolve_key(key: str | None) -> str` (returns the effective key), `keys() -> tuple[str, ...]`, and a `default_key` property. An unknown key raises a new application exception that carries the offending value and the registered keys. It must be a subclass of (or mapped the same way as) the existing application validation exception.
2. `CreateProduction`: its input DTO gains `video_model: str | None`. The use case resolves the effective key through the registry **before anything is stored**, so an unknown model fails cleanly with nothing persisted, and stores the resolved key on the `Production`.
3. `StartProduction`, the `GetProductionStatus` tick and the startup reconciliation: obtain the port with `registry.resolve(production.video_model)`. The capability check (Module 8, Chunk 3) must run against **that** port's capabilities, before anything is submitted.
4. From the first call to the last, a production uses the same port. No call for a production may go to a different port.
5. Single-video use cases (D9): leave them wired to the default model.
6. Replace the single injected generation port in the affected use cases with the registry. Every call site listed in Chunk 0 item 7 must be converted. Report any you could not.
**Constraints:** no infrastructure imports in `application/`.
**Tests (fakes only):** register two fake providers, A under `ltx-video` and B under `wan-video`, each recording what it receives:
- no model → A receives everything, B receives nothing; stored key is `ltx-video`
- `wan-video` → only B receives submits, status checks and next-scene submissions across the whole production
- restart simulation: fresh use-case instances plus the same persisted `wan-video` production resume on B, with no duplicate submission
- unknown model → rejected before storing and before submit
- capability missing on B → rejected before submit
- legacy production without `video_model` (loaded as `ltx-video`) is driven by A
- changing the registry's default after a production is stored does not re-route that production
**Documentation:** `docs/use-cases.md`, `docs/ports.md`; `AI_state/ARCHITECTURE_STATE.md`, `PROGRESS.md`.
**Completion criteria:** all application tests green with fakes only. **continue to the next chunk.**

---

### CHUNK 3 — Extract the shared generation logic (behaviour-preserving refactor)

**Objective:** make the second adapter possible without duplicating the first.
**Preconditions:** Chunk 2.
**Files:** the existing generation adapter (`infrastructure/generation/ltx25/adapter.py`) and a new shared module beside it (for example `infrastructure/generation/shared/`).
**Instructions:**
1. Move the logic that translates a batch of requests plus reference assets into the notebook payload, translates the compute result back into `GenerationResult`, and declares capabilities into a shared implementation (shared base class or shared helper; your choice, justify it in the report).
2. The ltx adapter becomes a thin specialisation of it. Parameters that may differ per adapter: the injected `ComputeExecutionPort`, the `provider_name`, and the declared capabilities (identical today).
**Constraints:** **zero behaviour change.** The Module 8 golden test and every existing test must pass **unmodified**. If any existing test needs editing, STOP and report.
**Tests:** the existing suite plus the Module 8 golden test, untouched and green.
**Documentation:** `docs/adapters/wan2gp-generation.md` (or the real adapter doc); `AI_state/ARCHITECTURE_STATE.md`.
**Completion criteria:** full suite green with no test changes. **continue to the next chunk**

---

### CHUNK 4 — Kaggle compute adapter: notebook name as a parameter, shared account pool

**Objective:** one adapter class can drive any named notebook; both notebooks share account state.
**Preconditions:** Chunk 3.
**Files:** `infrastructure/compute/kaggle/adapter.py`, `accounts.py`.
**Instructions:**
1. `KaggleComputeAdapter` takes `notebook_name` as a constructor parameter. Every identifier derived from the notebook name (slug, title, kernel-metadata id, anything Chunk 0 item 1 classified as notebook identity, and the dataset name if and only if Chunk 0 shows it is derived from the notebook name) is built from that parameter. No literal notebook name remains inside the adapter.
2. **Account pool is shared.** Kaggle allows one in-flight generation per account (Module 1 §23), so account ownership of an in-flight run is an account-level fact, not a notebook-level one. There must be exactly **one** account pool instance, injected into both compute adapters, including its persisted in-flight ownership. A wan run must never be assigned to an account that owns an in-flight ltx run, and vice versa.
3. The persisted external reference of a Kaggle job records the notebook name together with the account, so a resumed job is always polled against the correct notebook.
4. The ltx instance, built with `ltx-video`, behaves identically to today.
**Constraints:** the six validated behaviours from Module 1 Chunk 4 (docker pin stripped, both metadata layers patched, explicit status markers, clean output folder, positional `datasets delete`, persisted account ownership) apply to every notebook unchanged. Do not alter submission, polling or error handling.
**Tests (mocked `kaggle` CLI, no network):** run the existing behaviour tests parametrised over both notebook names, and add:
- every CLI invocation for the wan adapter uses `wan-video` and never `ltx-video` (and the reverse)
- two adapters sharing one pool: while an account is in flight for one, the other is never assigned that account
- the `NameResolutionError` regression test passes for both
- external reference contains the notebook name; a resumed job polls the right notebook
**Documentation:** `docs/adapters/kaggle-compute.md`; `AI_state/ARCHITECTURE_STATE.md`, `KNOWN_ISSUES.md` if anything new surfaces.
**Completion criteria:** all adapter tests green for both names, existing tests unmodified. **continue to the next chunk**

---

### CHUNK 5 — The wan-video generation adapter

**Objective:** the second adapter, built on the shared implementation.
**Preconditions:** Chunk 4.
**Files:** a new adapter next to the ltx one, following the repo's naming convention (for example `infrastructure/generation/wanvideo/adapter.py`; avoid any class name that could be confused with the existing `Wan2GP` naming).
**Instructions:**
1. Thin specialisation of the Chunk 3 shared implementation. `provider_name` is `wan-video`. It receives its own `ComputeExecutionPort` (the wan compute adapter). It declares the same capabilities as ltx does today, including `REFERENCE_ASSETS`.
2. It produces exactly the Module 8 §3.2 payload. `model` never appears in it.
**Constraints:** no Kaggle calls here. No copied translation code.
**Tests:**
- golden test: the Appendix A request (minus `model`) produces `jobs.json` structurally identical to the **existing** Module 8 fixture; do not duplicate the fixture
- the same workload, when submitted through the fake compute port, is recorded as targeting the wan compute instance
- the shared `VideoGenerationPort` contract suite passes for this adapter using the fake compute port
**Documentation:** `docs/adapters/wan-video-generation.md` (new, per the Module 1 Section 27 template: purpose, responsibilities, non-responsibilities, interface, failure behaviour, configuration); `AI_state/ARCHITECTURE_STATE.md`, `PROGRESS.md`.
**Completion criteria:** golden and contract tests pass. **continue to the next chunk.**

---

### CHUNK 6 — Configuration and composition root

**Objective:** wire everything from config; fail fast on bad configuration.
**Preconditions:** Chunk 5.
**Files:** `config.py`, `api/dependencies.py` (composition root).
**Instructions:**
1. `config.py` gains: `DEFAULT_VIDEO_MODEL` (default `ltx-video`), `LTX_NOTEBOOK_NAME` (default `ltx-video`), `WAN_NOTEBOOK_NAME` (default `wan-video`). Match the file's existing naming and loading style.
2. Composition root: build one account pool; build two compute adapters (one per notebook name); build two generation adapters; register them in the `VideoModelRegistry` under `ltx-video` and `wan-video`; inject the registry into the use cases.
3. If `DEFAULT_VIDEO_MODEL` is not a registered key, the app refuses to start with a clear message.
4. `GENERATION_PROVIDER`: leave its existing behaviour working. In the report, say how it relates to the new default, and propose (do not implement without approval) any simplification.
5. At each submit, log one line with the production id, the resolved model key and the notebook name. Never log credentials.
**Tests:** composition test (registry contains both keys; default resolves to ltx; a bad default aborts startup); the existing startup reconciliation test still passes.
**Documentation:** `docs/api.md` (configuration section); `AI_state/CURRENT_STATE.md`.
**Completion criteria:** app starts with defaults and with `WAN_NOTEBOOK_NAME` overridden. **continue to the next chunk.**

---

### CHUNK 7 — API layer

**Objective:** accept `model` at the boundary and return clean errors.
**Preconditions:** Chunk 6.
**Files:** `api/schemas.py`, `api/routers/production.py`, `api/error_handlers.py`.
**Instructions:**
1. Add optional top-level `model: str | None = None` to the production request schema. **Do not** hardcode the allowed values in the schema (no `Literal`/enum): the registry is the single source of truth, so adding a third model later needs no schema change. Explicit `null` must be rejected, not treated as absent (use a validator that distinguishes "not provided" from `null`).
2. Router maps `model` to the DTO's `video_model`. No business logic in the route.
3. Errors follow the project's existing validation convention. The message names the path and lists the registered values, for example: `model: unknown model 'foo'; registered models: ltx-video, wan-video`.
4. Status and result responses add `model` (additive only; existing shape unchanged).
5. Single-video endpoints untouched.
**Tests:** no `model` → accepted, resolved to `ltx-video`; `"ltx-video"` accepted; `"wan-video"` accepted; `null`, `""`, `"foo"`, `123`, `"WAN-VIDEO"` rejected with a clean body and no traceback; Appendix A accepted; legacy `scenes` body accepted; unknown top-level fields still rejected; response contains `model`.
**Documentation:** `docs/api.md`; `docs/adding-a-video-model.md` (new, one page: adding a third model means a config key, one adapter instance and one registration line, with no changes to domain, use cases or schema); `AI_state/CURRENT_STATE.md`.
**Completion criteria:** all API tests green; the Chunk 0 "before" failure is gone. **continue to the next chunk.**

---

### CHUNK 8 — Regression, documentation and manual verification

**Objective:** prove nothing broke and both routes work end to end.
**Preconditions:** Chunk 7.
**Instructions:**
1. Run the full suite and the architecture tests. Report honestly. Never edit a test's expectations to make it pass.
2. Bring `docs/` and `AI_state/*` fully current, including `SESSION_HANDOFF.md`.
3. Manual checks for the **human owner** (do not claim they passed):
   a. POST the Appendix A payload **without** `model`; confirm the log line shows `ltx-video` and only the ltx-video notebook is pushed/started.
   b. POST it **with** `"model": "wan-video"`; confirm the log line shows `wan-video`, the wan-video notebook runs, the pushed `jobs.json` is identical to (a) and contains no `model` key, and all scene clips arrive and the production reaches `SUCCEEDED`.
   c. Kill the API mid-way through a wan-video production and restart it; confirm it resumes on wan-video with no duplicate run.
   d. POST `"model": "foo"`; confirm a clean error and nothing created.
   e. With two or more accounts: start a wan production while an ltx production is in flight; confirm they use different accounts.
**Final report:** what changed per chunk, what is unverified, remaining risks.
**Completion criteria:** the owner confirms (a) to (d).

---

## 6. Acceptance checklist

- [ ] A request without `model` behaves exactly as before and routes to `ltx-video`.
- [ ] `"model": "wan-video"` routes the whole production to the wan-video notebook.
- [ ] An unknown, null or empty `model` is rejected cleanly with nothing stored.
- [ ] The pushed `jobs.json` never contains `model` and is identical for both notebooks.
- [ ] The resolved model is persisted; status polling and restart-resume use the stored value.
- [ ] Old persisted productions still load and run on `ltx-video`.
- [ ] Both notebooks share one account pool; one account never has two in-flight runs.
- [ ] No notebook name literal exists outside config, composition registration, the legacy constant, tests and docs.
- [ ] Existing tests pass unmodified.
- [ ] `domain/` and `application/` still have zero infrastructure imports.
- [ ] `AI_state/SESSION_HANDOFF.md` alone is enough to resume.

## 7. Deferred (explicitly not in this module)

- Mixing models inside one production (per-job routing).
- A `GET /models` discovery endpoint.
- A `model` field on the single-video endpoints.
- Per-model capability differences beyond what each adapter declares.
- Creating or versioning the wan-video notebook source.

---

## Appendix A — Example request using the new field

`model` is the only addition to the existing schema. Everything else is as in Module 8.

```json
{
  "model": "wan-video",
  "reference_assets": [
    {
      "asset_id": "presenter",
      "required": true,
      "creation": {
        "method": "generate",
        "prompt": "A consistent fictional technology presenter: a 30-year-old Black man with close-cropped hair, neat short beard, charcoal crew-neck shirt and calm, articulate expression. Neutral professional appearance, full upper-body reference, front three-quarter view, realistic documentary-video style.",
        "aspect_ratio": "16:9"
      }
    },
    {
      "asset_id": "studio",
      "required": true,
      "creation": {
        "method": "generate",
        "prompt": "A compact modern technology explainer studio: dark slate wall, warm practical lamp on one side, a large vertical monitor on the other, subtle teal accent lighting, desk with a closed laptop. Fixed layout and palette, no readable text.",
        "aspect_ratio": "16:9"
      }
    }
  ],
  "jobs": [
    {
      "job_id": "01_technology_presenter_scene_01",
      "prompt": "A medium-wide, eye-level shot of the presenter standing in the established studio, facing camera. He introduces an idea with restrained hand gestures; the monitor glows softly behind him. Camera remains locked. End with him turning his attention toward the monitor and raising one hand toward it, holding that pose for the final half-second.",
      "duration_seconds": 5,
      "chain_from_previous": false,
      "reference_asset_ids": ["presenter", "studio"],
      "aspect_ratio": "16:9 Landscape",
      "resolution": "Fast Preview (384p - ~1-2 min)",
      "seed": 4201
    },
    {
      "job_id": "01_technology_presenter_scene_02",
      "prompt": "Continue from the exact final pose: the presenter is still beside the monitor with one hand raised. The camera makes a slow, controlled push-in as he gestures toward a clean abstract interface of glowing nodes and connected lines on the screen. No legible words or numbers. End with his hand hovering beside one bright node, holding the composition steady.",
      "duration_seconds": 5,
      "chain_from_previous": true,
      "reference_asset_ids": ["presenter", "studio"],
      "aspect_ratio": "16:9 Landscape",
      "resolution": "Fast Preview (384p - ~1-2 min)",
      "seed": 4202
    },
    {
      "job_id": "01_technology_presenter_scene_03",
      "prompt": "Continue from the same close composition and hovering hand. The presenter taps the bright node; a simple three-dimensional network visualization expands outward on the monitor. Keep the presenter and studio layout consistent; the animation is smooth and physically coherent. End with the network filling most of the monitor while his hand remains near its lower edge.",
      "duration_seconds": 5,
      "chain_from_previous": true,
      "reference_asset_ids": ["presenter", "studio"],
      "aspect_ratio": "16:9 Landscape",
      "resolution": "Fast Preview (384p - ~1-2 min)",
      "seed": 4203
    },
    {
      "job_id": "01_technology_presenter_scene_04",
      "prompt": "Hard cut to a new visual: macro close-up of a small edge-computing device on a clean workbench, with ventilation slots and a subtle status light. A hand places the device beside a compact sensor; the camera slides laterally at a measured pace. No brand marks or text. End with the device and sensor side by side, status light steady.",
      "duration_seconds": 5,
      "chain_from_previous": false,
      "reference_asset_ids": [],
      "aspect_ratio": "16:9 Landscape",
      "resolution": "Fast Preview (384p - ~1-2 min)",
      "seed": 4204
    },
    {
      "job_id": "01_technology_presenter_scene_05",
      "prompt": "Hard cut back to the established studio, medium shot. The presenter stands beside the monitor, now showing the same abstract network motif in the background. He concludes with a confident, measured gesture toward camera. Stable framing, natural facial movement, no lip-sync-dependent dialogue or readable text. End on a composed, still presenter.",
      "duration_seconds": 5,
      "chain_from_previous": false,
      "reference_asset_ids": ["presenter", "studio"],
      "aspect_ratio": "16:9 Landscape",
      "resolution": "Fast Preview (384p - ~1-2 min)",
      "seed": 4205
    }
  ]
}
```

The expected `jobs.json` for this request is the same structure with the `model` key removed. Removing the `model` line from this payload gives the request that routes to `ltx-video`.

## Appendix B — Routing table

| Request | Resolved key | Notebook | Result |
|---|---|---|---|
| no `model` | `ltx-video` | `LTX_NOTEBOOK_NAME` | accepted |
| `"model": "ltx-video"` | `ltx-video` | `LTX_NOTEBOOK_NAME` | accepted |
| `"model": "wan-video"` | `wan-video` | `WAN_NOTEBOOK_NAME` | accepted |
| `null`, `""`, `"foo"`, `123`, `"WAN-VIDEO"` | none | none | rejected, nothing stored |
