
from app.services.topic_classifier import classify_topic


test_messages = [
    "I'm stressed about my upcoming exams.",
    "I've been feeling lonely at university.",
    "I keep waking up during the night.",
    "I'm anxious about attending lectures.",
    "I'm struggling with my workload.",
    "I feel emotionally exhausted.",
    "I'm worried about my assignments.",
]


for index, message in enumerate(test_messages, start=1):
    topic = classify_topic(message)

    print(f"Test {index}")
    print(f"Message: {message}")
    print(f"Topic: {topic}")
    print("-" * 40)
