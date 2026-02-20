import os
from dotenv import load_dotenv

load_dotenv()


def get_config() -> dict:
    required = ["JIRA_URL", "JIRA_EMAIL", "JIRA_API_TOKEN", "ANTHROPIC_API_KEY"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Copy .env.example to .env and fill in your values."
        )

    return {
        "jira_url": os.environ["JIRA_URL"],
        "jira_email": os.environ["JIRA_EMAIL"],
        "jira_api_token": os.environ["JIRA_API_TOKEN"],
        "jira_project": os.getenv("JIRA_PROJECT", "APS"),
        "anthropic_api_key": os.environ["ANTHROPIC_API_KEY"],
        "user_display_name": os.getenv("JIRA_USER_DISPLAY_NAME", ""),
        "stale_threshold_days": int(os.getenv("STALE_THRESHOLD_DAYS", "2")),
    }
