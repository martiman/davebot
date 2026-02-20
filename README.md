# DaveBot

Autonomous AI agent that generates daily briefs about your JIRA tasks in the **APS** project.

## What it does

- **Daily brief** — A short, prioritized summary of your open tasks and team blockers
- **My tasks** — Shows your unresolved tasks grouped by priority
- **Stale tasks** — Flags colleague tasks stuck in the same status for more than 2 days

Uses Claude to turn raw JIRA data into concise, actionable summaries.

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

You'll need:
- A **JIRA API token** — generate at https://id.atlassian.com/manage-profile/security/api-tokens
- An **Anthropic API key** — get one at https://console.anthropic.com/

3. Set your JIRA display name in `.env` (must match your name in JIRA exactly).

## Usage

```bash
# One-shot daily brief
python -m src brief

# Show your open tasks
python -m src my-tasks

# Show stale colleague tasks (stuck > 2 days)
python -m src stale

# Run autonomously — generates a brief every day at 09:00
python -m src schedule
```

## Configuration

All config is via environment variables (`.env` file):

| Variable | Required | Default | Description |
|---|---|---|---|
| `JIRA_URL` | Yes | — | Your Atlassian instance URL |
| `JIRA_EMAIL` | Yes | — | Your JIRA email |
| `JIRA_API_TOKEN` | Yes | — | JIRA API token |
| `JIRA_PROJECT` | No | `APS` | JIRA project key |
| `ANTHROPIC_API_KEY` | Yes | — | Anthropic API key |
| `JIRA_USER_DISPLAY_NAME` | No | `""` | Your display name in JIRA |
| `STALE_THRESHOLD_DAYS` | No | `2` | Days before a task is considered stale |
