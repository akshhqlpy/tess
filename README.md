# Ticket Organizer

A Forge app for Jira Service Management that reads each new support ticket, works out what kind of problem it is and how urgent it is, checks whether it has been reported before, and either routes it automatically or asks the customer a clear question. A panel on the ticket shows what the app decided and why.

Built for Codegeist 2026. Category: Apps for Business Teams (support). Bonus track: Best Agents (Rovo).


## The problem

Support teams spend a lot of time reading tickets, labelling them, and noticing duplicates. Tickets get misrouted, urgent ones wait, and the same problem is reported many times. Existing triage often applies a label with no explanation, so people stop trusting it.

## How it works

1. A customer creates a ticket.
2. A Jira Automation rule runs the Rovo agent on the new ticket.
3. The agent searches existing tickets for similar ones, then returns a verdict (category, priority, queue, possible duplicate, missing information, confidence, reasons and evidence).
4. The Automation rule applies the verdict according to the confidence rules below.
5. A panel on the ticket shows the verdict, the evidence quoted from the ticket, and the reasons.


## Parts of the app

| Part | Forge module | What it does |
|---|---|---|
| Triage agent | `rovo:agent` | Reads a ticket and returns the verdict. |
| Similar-ticket search | `rovo:action` (GET) | Finds earlier tickets that describe the same problem. |
| Automation rule | Jira Automation | Runs the agent and applies the verdict. |
| Ticket panel | Jira issue panel | Shows the verdict, evidence and reasons. |

## Repository layout

```
agent/          The agent prompt
docs/           The verdict contract and design notes
test-tickets/   Made-up tickets used to test the agent
(Forge app code is added here by the team)
```

The verdict format is defined in `docs/verdict-contract.md`. All parts depend on it, so change it only by agreement.

## Test data

All tickets in `test-tickets/` are invented for testing. No real customer or company data is used anywhere in this project.

## Accuracy

## Set up for the Judge

## How To Try

## Team


## Tech

Atlassian Forge, Rovo agent and action modules, Jira Service Management, Jira Automation.
