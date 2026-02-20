"""JIRA client for fetching tasks, detecting stale issues, and gathering daily brief data."""

from datetime import datetime, timezone
from dataclasses import dataclass, field
from jira import JIRA


@dataclass
class TaskInfo:
    key: str
    summary: str
    status: str
    assignee: str
    priority: str
    issue_type: str
    created: str
    updated: str
    days_in_current_status: float = 0.0
    labels: list[str] = field(default_factory=list)


class JiraClient:
    def __init__(self, url: str, email: str, api_token: str, project: str):
        self.project = project
        self.jira = JIRA(server=url, basic_auth=(email, api_token))

    def get_my_open_tasks(self, display_name: str) -> list[TaskInfo]:
        """Get all unresolved tasks assigned to the current user."""
        jql = (
            f'project = {self.project} AND assignee = "{display_name}" '
            f"AND resolution = Unresolved ORDER BY priority DESC, updated DESC"
        )
        return self._fetch_tasks(jql)

    def get_all_open_tasks(self) -> list[TaskInfo]:
        """Get all unresolved tasks in the project."""
        jql = (
            f"project = {self.project} AND resolution = Unresolved "
            f"ORDER BY priority DESC, updated DESC"
        )
        return self._fetch_tasks(jql)

    def get_stale_tasks(self, threshold_days: int = 2) -> list[TaskInfo]:
        """Get tasks from colleagues that have been in the same status for more than threshold_days."""
        tasks = self.get_all_open_tasks()
        return [t for t in tasks if t.days_in_current_status > threshold_days]

    def _fetch_tasks(self, jql: str) -> list[TaskInfo]:
        issues = self.jira.search_issues(
            jql,
            maxResults=200,
            expand="changelog",
        )
        tasks = []
        for issue in issues:
            days_in_status = self._days_in_current_status(issue)
            assignee = (
                issue.fields.assignee.displayName
                if issue.fields.assignee
                else "Unassigned"
            )
            tasks.append(
                TaskInfo(
                    key=issue.key,
                    summary=issue.fields.summary,
                    status=str(issue.fields.status),
                    assignee=assignee,
                    priority=str(issue.fields.priority),
                    issue_type=str(issue.fields.issuetype),
                    created=str(issue.fields.created),
                    updated=str(issue.fields.updated),
                    days_in_current_status=days_in_status,
                    labels=issue.fields.labels or [],
                )
            )
        return tasks

    def _days_in_current_status(self, issue) -> float:
        """Calculate how many days the issue has been in its current status by inspecting the changelog."""
        last_status_change = None

        for history in issue.changelog.histories:
            for item in history.items:
                if item.field == "status":
                    change_date = datetime.fromisoformat(
                        history.created.replace("Z", "+00:00")
                    )
                    if last_status_change is None or change_date > last_status_change:
                        last_status_change = change_date

        if last_status_change is None:
            # Never changed status — use creation date
            created = datetime.fromisoformat(
                str(issue.fields.created).replace("Z", "+00:00")
            )
            last_status_change = created

        now = datetime.now(timezone.utc)
        return (now - last_status_change).total_seconds() / 86400
