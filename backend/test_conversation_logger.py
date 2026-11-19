
from app.services.conversation_logger import (
    log_chat_turn,
    new_session_id,
    new_turn_id,
    CONVERSATION_FILE,
    PERFORMANCE_FILE,
)


session_id = new_session_id()
turn_id = new_turn_id()

log_chat_turn(
    participant_id="P_TEST",
    session_id=session_id,
    turn_id=turn_id,
    user_message="I'm stressed about my exams.",
    ai_response=(
        "Exam stress can be difficult. "
        "Try breaking revision into smaller tasks."
    ),
    risk_level="LOW",
    topic="EXAM_STRESS",
    response_route="LOW",
    classification_time_seconds=18.5,
    generation_time_seconds=22.4,
    total_response_time_seconds=40.9,
    rag_sources_count=1,
    used_fallback=False,
)

print("Logger test completed.")
print("Conversation CSV:", CONVERSATION_FILE)
print("Performance CSV:", PERFORMANCE_FILE)
