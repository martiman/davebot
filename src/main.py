"""DaveBot — autonomous daily JIRA brief agent.

Usage:
    python -m src.main brief          Generate today's daily brief
    python -m src.main my-tasks       Show my open tasks
    python -m src.main stale          Show colleague tasks stuck > 2 days
    python -m src.main schedule       Run autonomously, generating a brief every day at 09:00
"""

import argparse
import sys
import time

import schedule

from .config import get_config
from .jira_client import JiraClient
from .agent import DaveBot


def build_bot() -> DaveBot:
    cfg = get_config()
    jira = JiraClient(
        url=cfg["jira_url"],
        email=cfg["jira_email"],
        api_token=cfg["jira_api_token"],
        project=cfg["jira_project"],
    )
    return DaveBot(
        anthropic_api_key=cfg["anthropic_api_key"],
        jira_client=jira,
        user_display_name=cfg["user_display_name"],
        stale_threshold_days=cfg["stale_threshold_days"],
    )


def cmd_brief(bot: DaveBot) -> None:
    print(bot.daily_brief())


def cmd_my_tasks(bot: DaveBot) -> None:
    print(bot.my_tasks())


def cmd_stale(bot: DaveBot) -> None:
    print(bot.stale_tasks())


def cmd_schedule(bot: DaveBot) -> None:
    print("DaveBot scheduler started. Will generate daily brief at 09:00.")
    print("Press Ctrl+C to stop.\n")

    def job():
        print("\n" + "=" * 60)
        print("DAILY BRIEF")
        print("=" * 60)
        print(bot.daily_brief())

    schedule.every().day.at("09:00").do(job)

    # Also run immediately on start
    job()

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nDaveBot stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DaveBot — autonomous daily JIRA brief agent"
    )
    parser.add_argument(
        "command",
        choices=["brief", "my-tasks", "stale", "schedule"],
        help="Command to run",
    )
    args = parser.parse_args()

    bot = build_bot()

    commands = {
        "brief": cmd_brief,
        "my-tasks": cmd_my_tasks,
        "stale": cmd_stale,
        "schedule": cmd_schedule,
    }
    commands[args.command](bot)


if __name__ == "__main__":
    main()
