"""AI agent that uses Claude to generate daily JIRA briefs."""

import anthropic
from .jira_client import JiraClient, TaskInfo


DAILY_BRIEF_SYSTEM = """You are DaveBot, a concise project assistant. You create short,
actionable daily briefs from JIRA data. Keep it crisp — bullet points, no fluff.
Use this structure:
1. A one-line greeting with today's date
2. "Your open tasks" — grouped by priority
3. "Stale tasks" — colleague tasks stuck in the same status for over 2 days
4. A one-line actionable suggestion

Format using markdown. Use task keys like [APS-123] as references."""


def _format_tasks_for_prompt(tasks: list[TaskInfo]) -> str:
    if not tasks:
        return "  (none)\n"
    lines = []
    for t in tasks:
        lines.append(
            f"  - [{t.key}] {t.summary} | Status: {t.status} | Priority: {t.priority} "
            f"| Assignee: {t.assignee} | Type: {t.issue_type} "
            f"| Days in status: {t.days_in_current_status:.1f}"
        )
    return "\n".join(lines) + "\n"


class DaveBot:
    def __init__(
        self,
        anthropic_api_key: str,
        jira_client: JiraClient,
        user_display_name: str,
        stale_threshold_days: int = 2,
    ):
        self.client = anthropic.Anthropic(api_key=anthropic_api_key)
        self.jira = jira_client
        self.user_display_name = user_display_name
        self.stale_threshold_days = stale_threshold_days

    def daily_brief(self) -> str:
        """Generate the full daily brief using Claude."""
        my_tasks = self.jira.get_my_open_tasks(self.user_display_name)
        stale_tasks = self.jira.get_stale_tasks(self.stale_threshold_days)
        # Exclude the user's own tasks from the stale list
        stale_colleague_tasks = [
            t for t in stale_tasks if t.assignee != self.user_display_name
        ]

        prompt = (
            "Generate a daily brief from the following JIRA data.\n\n"
            f"## My open tasks ({self.user_display_name})\n"
            f"{_format_tasks_for_prompt(my_tasks)}\n"
            f"## Colleague tasks stuck > {self.stale_threshold_days} days in same status\n"
            f"{_format_tasks_for_prompt(stale_colleague_tasks)}"
        )

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=DAILY_BRIEF_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    def my_tasks(self) -> str:
        """Show a Claude-summarized view of the user's open tasks."""
        tasks = self.jira.get_my_open_tasks(self.user_display_name)

        prompt = (
            "Summarize these open JIRA tasks for me in a concise, prioritized list. "
            "Group by priority. Highlight anything that looks urgent.\n\n"
            f"{_format_tasks_for_prompt(tasks)}"
        )

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=DAILY_BRIEF_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    def stale_tasks(self) -> str:
        """Show a Claude-summarized view of stale colleague tasks."""
        stale = self.jira.get_stale_tasks(self.stale_threshold_days)
        stale_colleague_tasks = [
            t for t in stale if t.assignee != self.user_display_name
        ]

        prompt = (
            f"These colleague tasks have been stuck in the same status for over "
            f"{self.stale_threshold_days} days. Summarize them grouped by assignee. "
            "Flag the most concerning ones.\n\n"
            f"{_format_tasks_for_prompt(stale_colleague_tasks)}"
        )

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=DAILY_BRIEF_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
