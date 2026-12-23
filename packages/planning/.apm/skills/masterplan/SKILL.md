---
name: masterplan
description: Generate a holistic product vision from Linear tickets. Pulls backlog, to-do, and in-progress tickets and synthesises them into a status-agnostic overview. Use when starting a new feature to understand the bigger picture, onboarding to the project, or when AI needs context on long-term goals. Supports refreshing existing masterplans with latest data.
---

# Masterplan Generator

Synthesise Linear tickets, projects and initiatives into a document that says what the product should do and why. Agents read it as context while they implement features, so it never says whether anything is done, in progress or planned.

## Scope

- Use the criteria the user gave: team, project, label, priority, assignee, cycle or search query. If they gave none, ask one multiple-choice question that offers the whole workspace, each team, each active project and free text. Use the `deep-interview` skill only when the described scope is genuinely ambiguous, such as "the AI stuff".
- Unless the user says otherwise, include only the Linear state types `backlog`, `unstarted` and `started`, and leave out archived tickets.
- Show the resolved filters and get the user's approval before fetching, on a refresh too.
- Fetch every matching ticket through the Linear MCP server. If it is unavailable, stop and say so. If more than 500 tickets match, offer to narrow the scope.

## Write

Save to `.foundry/masterplans/{YYYY-MM-DD_HH-MM-SS}_{description}_masterplan.md`, where the description is two to four words in kebab-case. Aim for 200–500 lines.

- Write in the present tense ("Users can Y"), in the tickets' own terminology.
- Leave out ticket IDs, statuses, assignees, priorities and dates.
- Group by functional area across project boundaries. Do not list tickets one by one.

Use this structure. Refresh reads the `Criteria` block, so keep its keys exactly. Omit Strategic Context when Linear has no initiatives.

````markdown
# Masterplan: {Title}

> {One-paragraph summary}

This masterplan describes the desired state of the product. It does not say
whether a feature has been implemented. Do not update it to reflect
implementation progress.

## Metadata

- **Generated**: {YYYY-MM-DD_HH-MM-SS}
- **Last refreshed**: {YYYY-MM-DD_HH-MM-SS or "—"}
- **Scope**: {description}
- **Tickets analysed**: {count}

### Criteria

```
team: {team name or "all"}
project: {project name or "all"}
states: backlog, unstarted, started
labels: {comma-separated or "none"}
priority: {1-4 or "any"}
assignee: {name or "any"}
cycle: {cycle or "any"}
query: {search query or "none"}
```

## Product Vision

## Feature Areas

### {Area}

- **{Capability}**: {desired behaviour}

## Cross-Cutting Concerns

## Feature Relationships

## Strategic Context
````

Finish with the file path, the ticket count and the key themes.

## Refresh

Use the file the user names, or the newest in `.foundry/masterplans/`. Take the filters from its `Criteria` block, treating a missing key as no filter, then fetch and synthesise again. Overwrite the file under the same name, and update `Generated` and `Last refreshed`. Report the old and new ticket counts, and any feature areas added or removed.
