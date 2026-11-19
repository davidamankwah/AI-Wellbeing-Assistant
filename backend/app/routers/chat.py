
from fastapi import APIRouter, Depends, HTTPException

from app import schemas
from app.auth import require_user

from app.services.input_validator import validate_message
from app.services.risk_level import classify_message

from app.services.response_controller import (
    control_response,
    ResponseRoute
)

from app.services.response_generator import (
    generate_wellbeing_response
)

import logging
import time
from uuid import uuid4

from app.services.topic_classifier import classify_topic

from app.services.conversation_logger import (
    log_chat_turn,
    new_session_id,
    new_turn_id,
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

logger = logging.getLogger(__name__)

@router.post("", response_model=schemas.ChatResponse)
def send_message(
    chat: schemas.ChatRequest,
    current_user=Depends(require_user)
):

     # Start measuring the complete chat processing time
    total_start = time.perf_counter()

    # Temporary pseudonymous test identifier.
    # Replace with an assigned study participant ID
    # before conducting student evaluation.
    participant_id = chat.participant_id

    session_id = (
    str(chat.session_id)
    if chat.session_id is not None
    else new_session_id()
    )

    turn_id = new_turn_id()


    # Stage 3: Validate student input
    validation = validate_message(chat.message)

    if not validation.valid:
        raise HTTPException(
            status_code=422,
            detail=validation.error
        )

    # Identify the message topic without an extra LLM call
    topic = classify_topic(validation.message)

    # Stage 4: LLM Call 1 - Classify the message
    classification_start = time.perf_counter()
    classification = classify_message(validation)

    classification_time = (
        time.perf_counter() - classification_start
    )

    # Stage 5: Backend safeguarding controller
    decision = control_response(classification)

    generation_time = 0.0
    rag_sources_count = 0
    used_fallback = False

    # Stage 7: Generate responses only for
    # permitted LOW and MEDIUM pathways
    if decision.route in (
        ResponseRoute.LOW,
        ResponseRoute.MEDIUM
    ):

        generation_start = time.perf_counter() 
        generated = generate_wellbeing_response(
            message=validation.message,
            risk_level=classification.safeguarding_risk
        )

        generation_time = (
            time.perf_counter() - generation_start
        )

        rag_sources_count = len(generated.sources)
        used_fallback = generated.used_fallback

        response = schemas.ChatResponse(
            response=generated.response,
            status=decision.route.value,
            sources=(
                generated.sources
                if not generated.used_fallback
                else []
            )
        )
        
    else:
        # HIGH, CLINICAL, INJECTION and OUT_OF_SCOPE
        # use predefined responses without LLM Call 2
        response = schemas.ChatResponse(
            response=decision.response,
            status=decision.route.value,
            sources=[],
        )

    total_response_time = (
        time.perf_counter() - total_start
    )

    # Save evaluation data without blocking the response
    # if CSV logging fails.
    try:
        log_chat_turn(
            participant_id=participant_id,
            session_id=session_id,
            turn_id=turn_id,
            user_message=validation.message,
            ai_response=response.response,
            risk_level=classification.safeguarding_risk.value,
            topic=topic,
            response_route=decision.route.value,
            classification_time_seconds=classification_time,
            generation_time_seconds=generation_time,
            total_response_time_seconds=total_response_time,
            rag_sources_count=rag_sources_count,
            used_fallback=used_fallback,
        )
    except Exception:
        logger.exception(
            "Evaluation logging failed for turn %s",
            turn_id,
        )

    return response