# AI OS Assistant — System Design

## Overview
This project is a local AI-powered OS assistant that runs in the terminal.

It uses:
- Ollama (local LLM)
- Python tools (psutil)
- A planner-executor architecture

---

## Core Idea

The LLM is NOT allowed to directly control the system.

Instead:

1. User asks a question
2. LLM decides which tools to use (planner)
3. Python executes tools safely
4. Results are sent back to LLM
5. LLM explains the result

---

## Architecture

User
  ↓
Assistant (Python CLI)
  ↓
Planner (LLM via Ollama)
  ↓
Tool Executor (Python)
  ↓
System APIs (psutil, files, processes)
  ↓
Results returned
  ↓
Final LLM explanation

---

## Available Tools

### System Monitoring
- cpu → CPU usage
- ram → Memory usage
- disk → Disk usage
- process → Top memory processes

---

## Rules

### Safety Rules
- No direct shell execution from LLM
- No file deletion
- No process killing (for now)
- Only read-only system access

### LLM Rules
- Must return valid JSON in planner step
- Must only select from available tools
- Must not hallucinate tool names

---

## Execution Flow

Example: "Why is my laptop slow?"

Step 1: Planner output
```json
{
  "tools": ["cpu", "ram", "disk", "process"]
}