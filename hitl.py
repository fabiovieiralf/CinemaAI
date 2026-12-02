import json
import uuid
from datetime import datetime, timezone
import config

STATE_FILE = config.STATE_DIR / "bookings.json"
AUDIT_FILE = config.STATE_DIR / "audit.jsonl"


def now():
    return datetime.now(timezone.utc).isoformat()


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())

    return {
        "movies": json.loads(
            (config.DATA_DIR / "movies.json").read_text()
        ),
        "requests": {}
    }


def save_state(state):
    config.STATE_DIR.mkdir(exist_ok=True)
    temporary = STATE_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2))
    temporary.replace(STATE_FILE)


def audit(event, **details):
    config.STATE_DIR.mkdir(exist_ok=True)

    with AUDIT_FILE.open("a") as file:
        file.write(json.dumps({
            "time": now(),
            "event": event,
            **details
        }) + "\n")


def create_pending(movie_id, quantity):
    if type(quantity) is not int or not 1 <= quantity <= 6:
        return {"error": "Quantity must be between 1 and 6."}

    state = load_state()

    movie = next(
        (m for m in state["movies"]
         if m["id"] == movie_id.upper()),
        None
    )

    if movie is None:
        return {"error": "Movie not found."}

    if movie["available_seats"] < quantity:
        return {"error": "Not enough available seats."}

    request_id = uuid.uuid4().hex[:8]

    request = {
        "request_id": request_id,
        "movie_id": movie["id"],
        "movie": movie["title"],
        "showtime": movie["showtime"],
        "quantity": quantity,
        "total_usd": round(movie["price"] * quantity, 2),
        "status": "pending",
        "created_at": now()
    }

    state["requests"][request_id] = request
    save_state(state)

    audit("booking_pending", request_id=request_id)

    return {
        **request,
        "message": "Human approval required. Booking not confirmed."
    }


def resolve(request_id, decision):
    state = load_state()
    request = state["requests"].get(request_id)

    if request is None:
        return {"error": "Booking request not found."}

    if request["status"] != "pending":
        return {"error": "Request already resolved."}

    if decision not in ("approve", "deny"):
        return {"error": "Invalid decision."}

    if decision == "deny":
        request["status"] = "denied"
    else:
        movie = next(
            m for m in state["movies"]
            if m["id"] == request["movie_id"]
        )

        if movie["available_seats"] < request["quantity"]:
            return {"error": "Not enough available seats."}

        movie["available_seats"] -= request["quantity"]
        request["status"] = "approved"

    request["resolved_at"] = now()
    save_state(state)

    audit(
        "booking_resolved",
        request_id=request_id,
        decision=decision
    )

    return request


def list_pending():
    return [
        request
        for request in load_state()["requests"].values()
        if request["status"] == "pending"
    ]


def reset_state():
    for path in (STATE_FILE, AUDIT_FILE):
        if path.exists():
            path.unlink()
