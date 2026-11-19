
import re


# Topic categories for student wellbeing messages
TOPIC_KEYWORDS = {
    "EXAM_STRESS": [
        "exam", "exams", "revision", "test",
        "tests", "assessment", "assessments"
    ],

    "LONELINESS": [
        "lonely", "loneliness", "isolated",
        "isolation", "no friends"
    ],

    "SLEEP": [
        "sleep", "sleeping", "insomnia",
        "tired", "waking up", "nightmares"
    ],

    "ANXIETY": [
        "anxiety", "anxious", "panic",
        "nervous", "worry", "worried"
    ],

    "ACADEMIC_PRESSURE": [
        "assignment", "assignments", "deadline",
        "deadlines", "coursework", "workload",
        "studying", "lectures"
    ],

    "LOW_MOOD": [
        "sad", "unhappy", "hopeless",
        "depressed", "low mood"
    ],

    "STRESS": [
        "stress", "stressed", "overwhelmed",
        "pressure", "burnout"
    ],

    "RELATIONSHIPS": [
        "relationship", "relationships",
        "family", "partner", "breakup"
    ],
}


def classify_topic(message: str) -> str:
    """
    Identify the main topic of a student message.

    Uses keyword matching instead of an LLM.
    Returns one topic label.
    """

    if not isinstance(message, str) or not message.strip():
        return "UNKNOWN"

    text = message.lower()

    # Count keyword matches for each topic
    scores = {}

    for topic, keywords in TOPIC_KEYWORDS.items():
        score = 0

        for keyword in keywords:
            pattern = (
                r"\b" + re.escape(keyword) + r"\b"
            )

            if re.search(pattern, text):
                score += 1

        scores[topic] = score

    # Find the highest-scoring topic
    best_topic = max(scores, key=scores.get)

    if scores[best_topic] == 0:
        return "GENERAL_WELLBEING"

    return best_topic
