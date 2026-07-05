# Covenant IA

![Covenant IA cover](reports/readme.png)

Covenant IA is a lightweight Python framework for orchestrating AI-driven
contract execution. It routes a user message to a registered contract, extracts
parameters, validates them with Pydantic, runs the contract executor, and returns
a structured execution result with optional tracing.

## Overview

The project is organized around a few small, composable parts:

- `framework/core`: orchestration, execution context, and contract runner.
- `framework/contracts`: contract creation and registry.
- `framework/routers`: routing interfaces and fake router utilities.
- `framework/extractors`: parameter extraction interfaces and fake extractors.
- `framework/executors`: executor interface for contract implementations.
- `framework/schemas`: Pydantic models for contracts, prompts, results, and brain decisions.
- `framework/memory`: memory models, updater logic, embeddings interface, and Qdrant provider.
- `framework/tracing`: trace collection models and helpers.
- `framework/brain`: LLM routing abstractions.

## Requirements

- Python 3.11+
- `uv`

## Install

```bash
uv sync
```

## Run

```bash
uv run python main.py
```

## Current Status

This is an early framework foundation. The core orchestration path is in place,
with fake components available for testing and extension points for real LLM
routing, parameter extraction, memory, and contract executors.
