"""Shared test fixtures for idea records (T002)."""


def valid_idea() -> dict:
    return {
        "idea_id": "idea-001",
        "title": "Uber for dog grooming",
        "summary": "Mobile dog grooming marketplace",
        "category": "marketplace",
        "customer": ["dog owners"],
        "painful_job": "Finding trusted mobile dog groomers quickly",
        "workaround": "Google, Yelp, text chains",
        "promise": "Book trusted grooming faster",
        "why_now": "Local service booking expectations are rising",
        "business_model": "take_rate",
        "close_motion": "online",
        "delivery_mode": "web_app",
        "guesses": {
            "urgency_guess": 6,
            "retention_guess": 5,
        },
        "moat": "local supply density",
        "distribution": ["local SEO", "paid social"],
        "founder_fit_notes": "No direct grooming background",
        "status": "inbox",
    }
