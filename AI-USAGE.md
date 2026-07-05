# AI Usage

## Tools used

- **Claude (claude.ai)** — used before writing any code, to break the assignment into 5 phases and decide the stack (FastAPI + SQLite over Postgres, for reviewer-friendliness).
- **Claude Code** — used to implement each phase. Worked in a strict loop: one prompt per phase → manually verify the output (run it, curl it, read the code) → commit → next phase. Each commit in the git history corresponds to one phase.

## Prompts used

Each prompt was pasted into Claude Code as-is. Summarized here; full versions follow each summary.

### Phase 1 — Scaffold

**Full prompt:**

```
I'm building a small demo project called Link Order Tracker in this repo.
It will have a Python FastAPI backend and a React frontend. Set up ONLY the
project skeleton in this phase — no business logic yet.

Requirements:
1. Create this structure:
   - backend/  → FastAPI app
   - frontend/ → React app (use Vite, JavaScript, NOT TypeScript)
2. Backend:
   - backend/app/main.py with a FastAPI app exposing GET /health
     returning {"status": "ok"}
   - backend/requirements.txt with: fastapi, uvicorn, sqlalchemy,
     pytest, httpx
   - backend/app/__init__.py so it's a package
3. Frontend:
   - Scaffold a minimal Vite React app in frontend/
   - Strip it to a single App.jsx that renders "Link Order Tracker" as
     an h1. Remove demo assets, demo CSS content, and the React logo
     boilerplate. Keep index.css but nearly empty.
   - No extra libraries: no router, no UI framework, no axios.
4. Root level:
   - .gitignore covering Python (venv, __pycache__, *.db) and Node
     (node_modules, dist)
   - Do NOT write the README yet.
5. Tell me the exact commands to (a) create the venv and install
   backend deps, (b) run the backend, (c) install and run the frontend
   — but don't run long-lived servers yourself.

Constraints: keep everything minimal. No Docker, no linting config,
no CI. Don't add any feature I didn't list.
```

### Phase 2 — Domain logic & persistence

*State machine as a pure module, SQLAlchemy model, Pydantic schemas.*

**Full prompt:**

```
Phase 2 of the Link Order Tracker: implement the core domain logic and
persistence in the backend. NO API endpoints yet (except the existing
/health). No frontend changes.

Business rules:
1. An Order has these fields:
   - id: integer, auto-generated primary key
   - client_name: string, required, non-empty
   - target_url: string, required, non-empty
   - link_type: must be exactly "guest_post" or "niche_edit"
   - price: number, required, must be > 0
   - status: one of "requested", "in_progress", "live", "verified",
     "failed". New orders ALWAYS start as "requested" — never accept
     a caller-supplied status on creation.
2. Status lifecycle — ONLY these transitions are allowed:
   - requested → in_progress, requested → failed
   - in_progress → live, in_progress → failed
   - live → verified, live → failed
   Everything else is invalid, including skipping ahead, moving
   backwards, leaving terminal states, and same-status transitions.

Implementation requirements:
3. backend/app/state_machine.py:
   - ALLOWED_TRANSITIONS as a plain dict {status: set_of_next_statuses}
   - Pure function can_transition(current, new) -> bool
   - validate_transition(current, new) raising a custom
     InvalidTransitionError with a clear message.
   - ZERO imports from FastAPI or SQLAlchemy — pure Python only.
4. backend/app/models.py: SQLAlchemy Order model, enums stored as strings.
5. backend/app/database.py: SQLite engine (orders.db), SessionLocal,
   get_db dependency, create tables on startup.
6. backend/app/schemas.py: OrderCreate (NO status field), OrderRead,
   StatusUpdate. Validate price > 0 and non-empty strings.

Constraints: no endpoints yet, no timestamps, nothing beyond what's
listed. Keep files small and readable.
```

### Phase 3 — REST API

*`POST /orders`, `GET /orders` with filters, `PATCH /orders/{id}/status` with exact HTTP semantics (201/404/409/422), CORS for the Vite dev server.*

**Full prompt:**

```
Phase 3: implement the REST API endpoints, wiring up the existing
models, schemas, and state_machine. No frontend changes yet.

1. POST /orders — body OrderCreate; status ALWAYS set to "requested"
   server-side; 201 with OrderRead; invalid input → 422 via Pydantic.
2. GET /orders — optional query params status, link_type (AND logic);
   invalid filter values → 422, not an empty list; newest first.
3. PATCH /orders/{order_id}/status — body {"new_status": "..."};
   404 "Order not found" if missing; uses validate_transition; on
   InvalidTransitionError return 409 Conflict with the error message;
   on success return 200 with updated OrderRead.
4. CORS middleware allowing http://localhost:5173 (comment: permissive
   for local demo).

Constraints: no PUT/DELETE, no pagination, no auth. Keep routers thin —
validation lives in schemas and state_machine. Show example curls.
```

### Phase 4 — Tests

*Isolated per-test SQLite DB via dependency override; exhaustive transition matrix (all 6 valid transitions plus all 19 invalid pairs generated from the full 5×5 grid); API tests for creation defaults, client-supplied status, filters, happy path, and 409/404 paths.*

**Full prompt:**

```
Phase 4: write the automated test suite. No production code changes
unless a test exposes a real bug — if it does, stop and tell me first.

1. backend/tests/ with conftest.py: TestClient, get_db override to a
   separate fresh-per-test SQLite DB, create_order helper fixture.
2. test_state_machine.py (pure, no HTTP/DB):
   - Parametrized: all 6 allowed transitions return True
   - Exhaustive: all other 5x5 pairs (incl. same-status and out of
     verified/failed) return False
   - validate_transition raises InvalidTransitionError with statuses
     in the message
3. test_orders_api.py:
   - Creation: 201 + "requested"; body-supplied status ignored;
     bad link_type/price<=0/empty name → 422
   - Filters: all, by status, by type, combined; status=banana → 422
   - Transitions: full happy path; requested→live → 409 with status
     unchanged (verified via GET); verified/failed → anything → 409;
     missing id → 404

Plain pytest + httpx, parametrize where natural, exact assertions.
Run the suite and show full output.
```

### Phase 5 — React UI and README

*Minimal single-page UI: create form, filter dropdowns, table with per-status action buttons mirroring the backend transition map; README generated against the actual code, with this section written by hand.*

**Full prompts:**

```
[Phase 5a] Build the React frontend in frontend/, talking to
http://localhost:8000. Deliberately minimal. Single-page App.jsx (max
3 component files), no router/state lib/UI framework/axios, plain CSS.
1. Create form: client name, target URL, link type select, price;
   POST /orders; show backend error detail on failure; never crash.
2. Filters: status + link type dropdowns; refetch GET /orders with
   query params; omit param when "All".
3. Table: ID, Client, URL, Type, Price, Status badge, Actions — one
   button per VALID next transition based on current status
   (requested→Start/Fail, in_progress→Mark Live/Fail, live→Verify/Fail,
   verified/failed→none). PATCH on click; surface 409 details. Keep
   the status→actions map in ONE constant mirroring the backend, with
   a comment that the backend is the source of truth.
4. Empty state: "No orders yet".
Constraints: no delete/edit/sorting/pagination; useState/useEffect only.
```

## What I verified myself

After every phase I ran the output before committing:

- curl smoke tests against all endpoints, including the invalid-transition and missing-order paths
- `pytest -v` run twice, to confirm test isolation
- a manual walkthrough of the UI happy path and failure path
- a final fresh clone into a clean directory, following the README line by line
