# Link Order Tracker

A demo app for an SEO agency to track link-building orders — guest posts and
niche edits — from request through verification. The core of the project is
a strict order status lifecycle: every transition is validated server-side,
and invalid transitions are rejected rather than silently allowed.

## Status lifecycle

```
requested → in_progress → live → verified
    ↓            ↓          ↓
  failed       failed     failed
```

`verified` and `failed` are terminal — no transitions are allowed out of
them. Any transition not shown above (skipping a step, moving backwards,
or transitioning to the same status) is rejected with `409 Conflict`.

## Tech stack

- Backend: FastAPI + SQLAlchemy + SQLite
- Frontend: React (Vite, JavaScript)
- Tests: pytest

SQLite is used instead of Postgres for zero-setup reviewability; all
queries go through SQLAlchemy, so switching to Postgres is a
connection-string change, not a rewrite.

## Prerequisites

- Python 3.10+
- Node 18+

## Running it

**Backend** (from the repo root):

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend** (in a separate terminal, from the repo root):

```bash
cd frontend
npm install
npm run dev
```

Open the app at `http://localhost:5173`. The backend's interactive API
docs (Swagger UI) are at `http://localhost:8000/docs`.

## Running the tests

```bash
cd backend
pytest -v
```

The suite proves the state machine exhaustively: all 6 valid transitions
succeed, all 19 other status pairs are rejected, and order creation always
starts at `requested` even if a caller supplies a different status.

## API reference

| Method | Path                     | Params / Body                                  | Status codes      |
|--------|--------------------------|-------------------------------------------------|--------------------|
| POST   | `/orders`                | Body: `client_name`, `target_url`, `link_type`, `price` | 201, 422 |
| GET    | `/orders`                | Query (optional): `status`, `link_type`         | 200, 422 |
| PATCH  | `/orders/{order_id}/status` | Body: `new_status`                           | 200, 404, 409, 422 |

## Scope decisions

- No auth — anyone with network access to the backend can use it.
- No delete or edit of existing orders — only status transitions.
- No pagination on `GET /orders` — fine at demo scale.
- No notifications (email/webhook) on status changes.
- The frontend's transition buttons mirror the backend's allowed
  transitions to guide the user, but they don't replace backend
  enforcement — every transition is re-validated server-side.
