export const API_URL = "http://localhost:8000"

export const STATUSES = [
  "requested",
  "in_progress",
  "live",
  "verified",
  "failed",
]

export const LINK_TYPES = ["guest_post", "niche_edit"]

// Mirrors the backend's ALLOWED_TRANSITIONS (app/state_machine.py).
// The backend is the source of truth and re-validates every transition;
// this only decides which buttons to show.
export const STATUS_ACTIONS = {
  requested: [
    { label: "Start", next: "in_progress" },
    { label: "Fail", next: "failed" },
  ],
  in_progress: [
    { label: "Mark Live", next: "live" },
    { label: "Fail", next: "failed" },
  ],
  live: [
    { label: "Verify", next: "verified" },
    { label: "Fail", next: "failed" },
  ],
  verified: [],
  failed: [],
}
