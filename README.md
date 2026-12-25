Nebula Agent — Custom CLI Coding Agent

A lightweight, terminal-based AI coding agent built with Python. Inspired by tools like Claude Code, this project explores the architecture of autonomous LLM agents, tool calling, and workspace safety.

## Tech Stack

* Language: Python 3
* LLM Integration: OpenAI SDK / OpenRouter API
* Core Concepts: Agentic loops, function calling, workspace sandboxing, safety guardrails, and shell execution.

## Core Capabilities

* Tool Calling & Execution: The agent can autonomously decide when to read files, write files, list directories, or execute shell commands.
* Workspace Sandboxing: Restricts file operations to a designated workspace directory to prevent unauthorized filesystem access.
* Safety Guardrails: Implements input sanitization, command validation, and confirmation/blocking rules for potentially destructive operations.
* Autonomous Code Generation: Demonstrated by generating a playable Python Snake game inside its workspace.
* Iterative Debugging: Can inspect generated files, execute scripts, and use execution results to iteratively debug its output.

## What I Learned

Building this project helped me understand how modern coding agents work under the hood:

* How the agent loop works (User Prompt → LLM Tool Call → Execute Tool → Return Result → Repeat).
* How to define tool schemas and integrate them with an LLM API.
* Why safety guardrails and workspace boundaries are essential when giving an LLM access to system tools.
* How to handle errors and unexpected tool calls gracefully.
* How multiple tools can work together to accomplish more complex tasks.

## Getting Started

1. Clone the repository

-git clone https://github.com/Nebula-Warps/Personal-AI-agent.git
cd Personal-AI-agent

2. Install dependencies

-pip install -r requirements.txt

3. Configure environment variables

-Copy .env.example to .env and add your own API key.

4. Run the agent

-python agent.py

## Demonstration

### Snake Game

The agent was prompted to generate a playable Python Snake game within its designated workspace.

<img width="4032" height="3024" alt="image" src="https://github.com/user-attachments/assets/f5bd8d7f-6d03-45c6-b5ed-ec3d1830505c" />

### Mario-Style Platformer

The agent was also tested by prompting it to generate a Mario-style platformer basic starting point in Python.

<img width="1600" height="1200" alt="image" src="https://github.com/user-attachments/assets/7124a876-9215-4dbc-a386-76771f22fe44" />

Please no that this is a basic starting point, not a finished game. You can use the generated code as a foundation and build your own game on top of it by adding mechanics, levels, visuals and other features.

## Limitations & Safety

This is an experimental personal project. Workspace restrictions and command guardrails provide safety measures but they should not be treated as a complete security boundary. Please review shell commands and avoid running the agent with access to sensitive files or systems.

## Future Improvements

* Expand the available toolset.
* Improve tool execution and error handling.
* Strengthen workspace and shell execution security.
* Improve autonomous planning and task execution.
