# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

DevUI is a sample app for debugging agents and workflows built with Microsoft Agent Framework. It provides a web UI and OpenAI-compatible API server with three modes of operation:

1. **Directory-based discovery**: Scans a directory for agents/workflows following a specific structure
2. **In-memory registration**: Programmatically register entities via `serve(entities=[...])`
3. **Sample gallery**: Shows curated examples when no entities are discovered

## Development Commands

### Environment Setup
```bash
# From python/ directory
uv sync --dev
source .venv/bin/activate

# Install package in editable mode
uv pip install -e .[dev]
```

### Running DevUI
```bash
# Run from samples directory (discovers all sample entities)
devui samples/ --port 8080

# Run programmatically with in-memory entities
python samples/in_memory_mode.py

# Run with tracing enabled
devui samples/ --tracing framework

# Run headless (API only, no UI)
devui samples/ --headless
```

### Testing & Quality
```bash
# Run tests with coverage
uv run poe test

# Type checking (strict mode enabled)
uv run poe mypy

# Format code
uv run poe fmt

# Lint
uv run poe lint

# Type checking with pyright
uv run poe pyright
```

### Frontend Development
```bash
cd frontend
yarn install
echo 'VITE_API_BASE_URL=http://localhost:8000' > .env.local
echo '' > .env.production

# Development server
yarn dev

# Build (automatically copies to backend static/)
yarn build
```

## Architecture

### Core Components

The system is organized into focused modules under `agent_framework_devui/`:

- **`_discovery.py`**: Entity discovery and registration
  - Scans directories for agent/workflow packages
  - Each package must export `agent` or `workflow` in `__init__.py`
  - Loads `.env` files from entity directories and parent entities directory
  - Supports remote entity loading from URLs (for gallery samples)
  - In-memory registration via `EntityDiscovery.register_entity()`

- **`_executor.py`**: Entity execution engine
  - Wraps Agent Framework agents/workflows for execution
  - Manages AgentThread instances for stateful conversations
  - Configures OpenTelemetry tracing based on `ENABLE_OTEL` environment variable
  - Thread storage maps thread_id → AgentThread and agent_id → thread_ids

- **`_mapper.py`**: Message format translation
  - Converts Agent Framework events to OpenAI response format
  - Handles 12 content types (TextContent, FunctionCallContent, WorkflowEvent, etc.)
  - Maintains sequence numbers and conversion contexts per request
  - Maps both standard OpenAI events and custom extensions (see dev.md for mapping table)

- **`_server.py`**: FastAPI server implementation
  - Provides OpenAI-compatible `/v1/responses` endpoint (streaming and sync)
  - Entity management endpoints (`/v1/entities`, `/v1/entities/{id}/info`)
  - Thread management endpoints (`/v1/threads`, `/v1/threads/{id}/messages`)
  - Serves static UI files when `ui_enabled=True`
  - Lazy-initializes executor on first request

- **`_session.py`**: Session management for multi-turn conversations
- **`_tracing.py`**: OpenTelemetry trace collection and event generation
- **`_cli.py`**: CLI entry point (`devui` command)
- **`models/`**: Pydantic models for requests/responses and entity metadata

### Entity Discovery Structure

For directory-based discovery, organize entities like this:

```
entities_dir/
├── my_agent/
│   ├── __init__.py      # Must export: agent = ChatAgent(...)
│   ├── agent.py
│   └── .env             # Optional: API keys, config
├── my_workflow/
│   ├── __init__.py      # Must export: workflow = WorkflowBuilder()...
│   ├── workflow.py
│   └── .env
└── .env                 # Optional: shared environment variables
```

The discovery system:
1. Imports each package's `__init__.py`
2. Looks for `agent` or `workflow` exports
3. Automatically loads `.env` files with `python-dotenv`
4. Generates entity metadata (id, name, description, tools, input schema)

### OpenAI API Compatibility

DevUI provides OpenAI-compatible endpoints. Key differences:

- Use `extra_body: {"entity_id": "agent_name"}` to specify which entity to run
- Supports both streaming (`stream: true`) and synchronous responses
- Custom event types for Agent Framework-specific content (traces, workflow events, function results)

### Tracing Architecture

DevUI supports multiple tracing modes via `--tracing` flag:
- `none`: No tracing
- `framework`: Framework-level traces only
- `workflow`: Workflow execution traces
- `all`: All available traces

Traces are collected via OpenTelemetry and exposed as `ResponseTraceEventComplete` events in the response stream.

## Testing Guidelines

- Tests use pytest with async support enabled
- Test files follow `test_<module>.py` naming
- Coverage reports exclude `__init__.py` files
- Key test areas:
  - `test_discovery.py`: Entity scanning and registration
  - `test_mapper.py`: Message format conversion
  - `test_execution.py`: Agent/workflow execution
  - `test_server.py`: API endpoint behavior

Run single test file:
```bash
pytest tests/test_discovery.py -v
```

## Configuration

Environment variables (set in `.env` or shell):

- `OPENAI_API_KEY`: OpenAI API key (required for OpenAI-based agents)
- `OPENAI_CHAT_MODEL_ID`: Model ID (e.g., `gpt-4o-mini`)
- `AZURE_OPENAI_ENDPOINT`: Azure OpenAI endpoint (alternative to OpenAI)
- `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME`: Azure deployment name
- `ENABLE_OTEL`: Enable Agent Framework observability (`true`/`false`)

## Type System

- Python 3.10+ required
- Strict mypy configuration enabled
- All functions must have type hints
- Use Pydantic models for request/response validation
- Pyright configured with strict mode
