"""The logic of the pipeline, as plain Python functions.

pipeline.py wires these into a Beam graph. Keeping them here means you can
test them in a second with pytest, without starting a pipeline at all:

    python -m pytest tests -q

There are three TODOs. Each has tests in tests/test_transforms.py that fail
until you finish it.
"""

import json
from datetime import datetime

# The fields every event must have before the pipeline lets it through.
REQUIRED = ("event_id", "shipment_id", "event_type", "event_time", "location")

OCEAN = ["BOOKED", "GATE_IN", "LOADED", "DEPARTED", "ARRIVED", "DISCHARGED", "GATE_OUT"]
AIR = ["BOOKED", "RECEIVED", "DEPARTED", "ARRIVED", "DELIVERED"]
KNOWN_EVENT_TYPES = set(OCEAN) | set(AIR) | {"DELAYED"}


def parse_event(raw):
    """Turn one raw message into an event dict, or None if it's unusable."""
    try:
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", errors="replace")

        event = json.loads(raw)

        if not isinstance(event, dict):
            return None

        if any(not event.get(field) for field in REQUIRED):
            return None

        if event["event_type"] not in KNOWN_EVENT_TYPES:
            return None

        # Event timestamps must be valid and include a timezone.
        timestamp = datetime.fromisoformat(event["event_time"])
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            return None

        return event

    except (json.JSONDecodeError, TypeError, UnicodeError, ValueError, OverflowError):
        return None
def event_timestamp(event):
    """Return the event's timestamp as Unix seconds."""
    return datetime.fromisoformat(event["event_time"]).timestamp()


def dedupe_key(event):
    """Return the unique identifier shared by duplicate events."""
    return event["event_id"]

def to_live_row(event):
    """One row of the live_events table."""
    return {
        "event_id": event["event_id"],
        "shipment_id": event["shipment_id"],
        "shipper_id": event.get("shipper_id"),
        "mode": event.get("mode"),
        "event_type": event["event_type"],
        "event_time": event["event_time"],
        "location": event["location"],
        "carrier": event.get("carrier"),
        "origin": event.get("origin"),
        "destination": event.get("destination"),
        "trade_lane": event.get("trade_lane"),
        "delay_hours": event.get("delay_hours"),
    }


def departure_row(port, count, window_start, window_end):
    """One row of the departures_by_port table: departures from one port in one window."""
    return {
        "window_start": window_start,
        "window_end": window_end,
        "port": port,
        "departures": count,
    }
