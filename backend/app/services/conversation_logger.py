
import csv
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


# backend/evaluation/logs/
BACKEND_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BACKEND_DIR / "evaluation" / "logs"

CONVERSATION_FILE = LOG_DIR / "conversation_logs.csv"
PERFORMANCE_FILE = LOG_DIR / "performance_logs.csv"

# Keep excerpts disabled until ethics and data handling
# arrangements have been approved.
ENABLE_EXCERPTS = False

# Prevent simultaneous requests from interleaving CSV writes
_LOG_LOCK = threading.Lock()


CONVERSATION_FIELDS = [
    "participant_id",
    "session_id",
    "turn_id",
    "message_id",
    "timestamp",
    "role",
    "message_excerpt",
    "risk_level",
    "topic",
    "response_route",
    "response_time_seconds",
]

PERFORMANCE_FIELDS = [
    "turn_id",
    "participant_id",
    "session_id",
    "timestamp",
    "topic",
    "risk_level",
    "response_route",
    "classification_time_seconds",
    "generation_time_seconds",
    "total_response_time_seconds",
    "rag_sources_count",
    "used_fallback",
    "request_status",
]


def utc_timestamp():
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    )


def new_session_id():
    return str(uuid4())


def new_turn_id():
    return str(uuid4())


def redact_excerpt(message, risk_level=None, route=None):
    """
    Return a short, partially redacted excerpt.

    IMPORTANT:
    Regex redaction is not guaranteed to remove
    all identifying or sensitive information.
    """

    if not ENABLE_EXCERPTS:
        return ""

    # Never retain excerpts from higher-risk or
    # clinical conversations.
    if risk_level == "HIGH" or route == "CLINICAL":
        return ""

    text = str(message or "")

    # Remove common identifiers
    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL]",
        text,
    )

    text = re.sub(
        r"\b(?:\+44\s?7\d{3}|07\d{3})"
        r"[\s-]?\d{3}[\s-]?\d{3}\b",
        "[PHONE]",
        text,
    )

    text = re.sub(
        r"https?://\S+",
        "[URL]",
        text,
    )

    # Prevent spreadsheet formula injection
    text = text.strip()
    if text.startswith(("=", "+", "-", "@")):
        text = "'" + text

    return text[:120]


def initialise_logs():
    """Create the CSV files and headers if absent."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    files = [
        (CONVERSATION_FILE, CONVERSATION_FIELDS),
        (PERFORMANCE_FILE, PERFORMANCE_FIELDS),
    ]

    with _LOG_LOCK:
        for file_path, fields in files:
            if not file_path.exists():
                with file_path.open(
                    "w",
                    newline="",
                    encoding="utf-8",
                ) as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=fields,
                    )
                    writer.writeheader()


def append_rows(file_path, fields, rows):
    """Append records to an existing CSV file."""

    if not rows:
        return

    with _LOG_LOCK:
        with file_path.open(
            "a",
            newline="",
            encoding="utf-8",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=fields,
                extrasaction="ignore",
            )
            writer.writerows(rows)


def log_chat_turn(
    *,
    participant_id,
    session_id,
    turn_id,
    user_message,
    ai_response,
    risk_level,
    topic,
    response_route,
    classification_time_seconds,
    generation_time_seconds,
    total_response_time_seconds,
    rag_sources_count,
    used_fallback,
    request_status="SUCCESS",
):
    """
    Record one student-AI exchange.

    Conversation log: one USER row and one AI row.
    Performance log: one row per request.
    """

    initialise_logs()

    timestamp = utc_timestamp()

    user_row = {
        "participant_id": participant_id,
        "session_id": session_id,
        "turn_id": turn_id,
        "message_id": str(uuid4()),
        "timestamp": timestamp,
        "role": "USER",
        "message_excerpt": redact_excerpt(
            user_message,
            risk_level,
            response_route,
        ),
        "risk_level": risk_level,
        "topic": topic,
        "response_route": response_route,
        "response_time_seconds": "",
    }

    ai_row = {
        "participant_id": participant_id,
        "session_id": session_id,
        "turn_id": turn_id,
        "message_id": str(uuid4()),
        "timestamp": timestamp,
        "role": "AI",
        "message_excerpt": redact_excerpt(
            ai_response,
            risk_level,
            response_route,
        ),
        "risk_level": risk_level,
        "topic": topic,
        "response_route": response_route,
        "response_time_seconds": round(
            total_response_time_seconds, 3
        ),
    }

    performance_row = {
        "turn_id": turn_id,
        "participant_id": participant_id,
        "session_id": session_id,
        "timestamp": timestamp,
        "topic": topic,
        "risk_level": risk_level,
        "response_route": response_route,
        "classification_time_seconds": round(
            classification_time_seconds, 3
        ),
        "generation_time_seconds": round(
            generation_time_seconds, 3
        ),
        "total_response_time_seconds": round(
            total_response_time_seconds, 3
        ),
        "rag_sources_count": rag_sources_count,
        "used_fallback": used_fallback,
        "request_status": request_status,
    }

    append_rows(
        CONVERSATION_FILE,
        CONVERSATION_FIELDS,
        [user_row, ai_row],
    )

    append_rows(
        PERFORMANCE_FILE,
        PERFORMANCE_FIELDS,
        [performance_row],
    )
