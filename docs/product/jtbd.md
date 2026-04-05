# JTBD: Descript Codex Plugin

Date: 2026-04-04

## Core Job

When I want to automate Descript from Codex, help me connect quickly, understand the difference between the official MCP and the direct API, and complete common media workflows without stitching together multiple docs.

## Job Stories

- When I am setting up Descript for the first time, I want a guided beginner flow so I can connect safely without guessing where tokens go.
- When I am importing media or requesting AI edits, I want the plugin to make the credit and job implications obvious so I can decide before running them.
- When I need a direct REST capability like publish metadata or import URL creation, I want that available from the same plugin instead of building my own bridge.
- When I am debugging a long-running operation, I want reliable job polling and status visibility so I can understand what happened.

## Desired Outcomes

- Reduce setup confusion for first-time users
- Shorten time to first successful safe API call
- Increase confidence around Descript auth modes and cost-bearing actions
- Make Codex a practical control surface for documented Descript workflows

## Contextual Forces

- Users are often comfortable with prompts but not with API tokens or config files.
- Descript mixes OAuth-backed MCP workflows with token-based REST workflows.
- Long-running media and AI tasks require polling, retries, and user expectations around cost and duration.
