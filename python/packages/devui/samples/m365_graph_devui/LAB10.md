# Lab 10 – Microsoft 365 Productivity Workflow with DevUI

> **📊 Smart M365 Briefing Generator**  
> A conditional workflow that intelligently fetches emails and/or calendar events from Microsoft Graph, then generates an AI-powered productivity summary with actionable next steps.

## 🎯 What You'll Learn

- ✅ Build **conditional branching workflows** with Case/Default patterns
- ✅ Integrate **Microsoft Graph API** for M365 data collection
- ✅ Design **efficient executors** that skip unnecessary API calls
- ✅ Visualize **workflow execution** in DevUI with real-time tracing
- ✅ Handle **type annotations properly** in Agent Framework workflows
- ✅ Debug **common pitfalls** (duplicate edges, type validation errors)

## Overview

This lab demonstrates a **conditional branching workflow** that collects Microsoft 365 data (emails and/or calendar events) and generates an AI-powered productivity briefing using the Agent Framework's workflow capabilities with DevUI visualization.

## What We Built

A flexible M365 productivity workflow that:
- ✅ **Conditionally collects** emails and/or calendar data based on user preferences
- ✅ **Avoids unnecessary API calls** by only fetching requested data
- ✅ **Generates intelligent summaries** using OpenAI's GPT models
- ✅ **Visualizes execution** in DevUI with real-time tracing

### Architecture

```
┌─────────────┐
│ User Input  │ (include_emails: bool, include_calendar: bool)
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ init_context    │ Initialize workflow state
└────────┬────────┘
         │
    ┌────▼─────────────────┐
    │ Conditional Branch   │
    └──────────┬───────────┘
               │
        ┌──────▼──────┐
        │ If emails?  │
        └──┬──────┬───┘
           │ Yes  │ No
           ▼      │
    ┌──────────┐ │
    │ collect_ │ │
    │ emails   │ │
    └────┬─────┘ │
         │       │
    ┌────▼───────▼───┐
    │ If calendar?   │
    └────┬───────────┘
         │ Yes/No
         ▼
    ┌──────────────┐
    │ collect_     │
    │ calendar     │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │ build_prompt │ Build AI prompt with only requested data
    └──────┬───────┘
           │
           ▼
    ┌──────────────────┐
    │ SUMMARY_AGENT    │ Generate markdown briefing
    └──────────────────┘
```

## Key Components

### 1. **Input Model** (`WorkflowInput`)
```python
class WorkflowInput(BaseModel):
    user_prompt: str = "Summarize today's Microsoft 365 updates."
    include_emails: bool = True      # Toggle email collection
    include_calendar: bool = True    # Toggle calendar collection
```

### 2. **Workflow State** (`M365Context`)
A single dataclass that flows through the entire workflow:
```python
@dataclass
class M365Context:
    user_prompt: str
    include_emails: bool
    include_calendar: bool
    emails: str = ""
    calendar: str = ""
```

### 3. **Executors**

#### **InitContextExecutor**
- Receives user input
- Initializes workflow state with user preferences
- Creates `M365Context` object

#### **CollectEmailsExecutor** 🔧
- **Only runs if** `include_emails=True`
- Calls Microsoft Graph API to fetch today's emails
- Updates `context.emails` field
- Marked as a **tool** for DevUI visualization

#### **CollectCalendarExecutor** 🔧
- **Only runs if** `include_calendar=True`
- Calls Microsoft Graph API to fetch today's calendar events
- Updates `context.calendar` field
- Marked as a **tool** for DevUI visualization

#### **BuildPromptExecutor**
- Intelligently builds prompt based on what was collected
- Only includes email/calendar sections if they were requested
- Yields final prompt to the AI agent

#### **M365BriefingAgent**
- ChatAgent powered by GPT-4o-mini
- Generates markdown briefing with actionable next steps

### 4. **Conditional Branching**
Uses `Case` and `Default` patterns for intelligent routing:

```python
# If emails requested → collect emails, else → skip to calendar
.add_switch_case_edge_group(
    init_context,
    [
        Case(condition=lambda ctx: ctx.include_emails, target=collect_emails),
        Default(target=collect_calendar)
    ]
)

# If calendar requested after emails → collect calendar, else → build prompt
.add_switch_case_edge_group(
    collect_emails,
    [
        Case(condition=lambda ctx: ctx.include_calendar, target=collect_calendar),
        Default(target=build_prompt)
    ]
)
```

## How to Use

### Prerequisites
1. **Microsoft Graph Authentication** (from Lab 09):
   - Complete device code flow, OR
   - Set `GRAPH_ACCESS_TOKEN_OVERRIDE` environment variable

2. **OpenAI API Key**:
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```

3. **Optional - Enable Tracing**:
   ```bash
   export LAB09_ENABLE_OTEL=true
   ```

### Running the Workflow

#### Option 1: Command Line
```bash
python -m samples.m365_graph_devui.lab10_workflow
```

Then open: **http://127.0.0.1:8094**

#### Option 2: Using uv
```bash
uv run python -m samples.m365_graph_devui.lab10_workflow
```

### Example Inputs

#### 📧 Email Only
```json
{
  "user_prompt": "What important emails did I receive today?",
  "include_emails": true,
  "include_calendar": false
}
```

**Workflow Path**: `init_context` → `collect_emails` → `build_prompt` → `SUMMARY_AGENT`

#### 📅 Calendar Only
```json
{
  "user_prompt": "What's on my schedule today?",
  "include_emails": false,
  "include_calendar": true
}
```

**Workflow Path**: `init_context` → `collect_calendar` → `build_prompt` → `SUMMARY_AGENT`

#### 📧📅 Both (Default)
```json
{
  "user_prompt": "Give me my daily Microsoft 365 briefing",
  "include_emails": true,
  "include_calendar": true
}
```

**Workflow Path**: `init_context` → `collect_emails` → `collect_calendar` → `build_prompt` → `SUMMARY_AGENT`

## Example Outputs

### Email + Calendar (Both)
```markdown
# Microsoft 365 Productivity Briefing

## Emails Received Today
📧 **10 emails total**

### Top Priority Items:
1. From: Uber Eats - Deals that score
2. From: changthuy174@gmail.com - Smart People Don't Like Me T-Shirt  
3. From: GovConWire - Gen Daily News Posts

## Calendar Events Today
📅 **3 events scheduled**

### Upcoming:
* OKR Planning (2:00 PM - 3:00 PM) - Conference Room B
* 1:1 with Sarah (3:30 PM - 4:00 PM) - Teams Meeting
* Team Sync (4:30 PM - 5:00 PM) - Recurring weekly

## Next Actions
1. ✅ Review lunch options before 2 PM meeting
2. 📝 Prepare OKR draft before planning session
3. 🤝 Prepare 1:1 talking points for Sarah
```

### Calendar Only (`include_emails=false`)
```markdown
# Calendar Summary

## Calendar Events Today
📅 **3 events scheduled**

* OKR Planning (2:00 PM - 3:00 PM)
* 1:1 with Sarah (3:30 PM - 4:00 PM)
* Team Sync (4:30 PM - 5:00 PM)

## Next Actions
1. 📝 Prepare for OKR planning session
2. 🤝 Review 1:1 agenda with Sarah
```

### Email Only (`include_calendar=false`)
```markdown
# Email Summary

## Emails Received Today
📧 **10 emails received**

### Noteworthy:
1. Uber Eats promotion
2. T-shirt marketing
3. GovConWire news digest

## Next Actions
1. 🗑️ Archive promotional emails
2. 📰 Review news digest
```

## DevUI Features

### 1. **Workflow Visualization**
- See the complete workflow graph with all executors
- Green connections show the execution path
- Conditional branches are clearly visible

### 2. **Events Tab**
- Track workflow execution in real-time
- See which executors are running
- Monitor message passing between executors

### 3. **Traces Tab**
- Deep dive into telemetry data
- View execution times for each executor
- Inspect message payloads and context flow

### 4. **Tools Tab** 🔧

**Note**: The Tools tab in DevUI primarily shows tools registered with **ChatAgents**, not workflow executors. 

In this workflow:
- `CollectEmailsExecutor` and `CollectCalendarExecutor` are **executors** (workflow steps), not tools in the Agent Framework sense
- To see these operations in DevUI, use the **Events** and **Traces** tabs instead
- The `M365BriefingAgent` (ChatAgent) would show its tools if it had any registered

**Alternative**: If you want email/calendar collection to appear as tools, you can:
1. Create them as actual `Tool` instances
2. Register them with the `M365BriefingAgent`
3. Let the agent call them instead of using workflow executors

However, the current approach (executors) provides better:
- ✅ Conditional execution control
- ✅ Visual workflow graph representation  
- ✅ Explicit orchestration logic
- ✅ Clearer execution order in traces

## Troubleshooting

### Issue: Tools Don't Show in DevUI Tools Tab

**Why**: The Tools tab shows tools registered with **ChatAgents**, not workflow executors. The email and calendar collection operations are implemented as **executors** (workflow orchestration steps), not as agent tools.

**Where to Find Them**:
- **Events Tab**: See `workflow.event.complete` for each executor (collect_emails, collect_calendar)
- **Traces Tab**: View detailed telemetry including execution time and data flow
- **Workflow Tab**: Visual graph shows all executors and their connections

**If You Want Them as Tools**: You would need to:
1. Define `Tool` instances (not executors) for email/calendar collection
2. Register tools with the `M365BriefingAgent`
3. Let the agent autonomously decide when to call them
4. Trade workflow control for agent autonomy

The current executor approach is recommended for predictable, orchestrated workflows.

### Issue: `isinstance() arg 2 must be a type` Error
**Root Cause**: The `from __future__ import annotations` import causes type annotations to be stored as strings, breaking the framework's validation.

**Solution**: Remove `from __future__ import annotations` from the top of the file.

### Issue: Workflow Collects Data I Didn't Request
**Solution**: Verify the conditional logic in your workflow definition and ensure `BuildPromptExecutor` checks the context flags:
```python
if context.include_emails and context.emails:
    parts.extend(["\n### Email Inbox\n", context.emails])
```

## Key Learnings

### 1. **Executor vs @executor Pattern**
- ❌ `@executor` decorator functions have type validation bugs
- ✅ `Executor` classes with `@handler` methods work reliably
- Use the class-based pattern for production workflows

### 2. **Type Annotations**
- Avoid `from __future__ import annotations` with agent_framework
- Use unparameterized `WorkflowContext` in handlers (no type arguments)
- Let the framework infer types from message passing

### 3. **Dataclass Design**
- Use a single, mutable dataclass for workflow state
- Avoid name collisions (don't name it `WorkflowContext`!)
- Default values enable optional fields: `emails: str = ""`

### 4. **Conditional Branching**
- `Case(condition=lambda ctx: ..., target=executor)` for conditional routing
- `Default(target=executor)` for fallback paths
- Avoid duplicate edges (each `source→target` must be unique)

### 5. **DevUI Integration**
- Mark executors as tools with metadata for better visualization
- Use descriptive executor IDs for easier debugging
- Enable tracing for production troubleshooting

## Next Steps

1. **Add More Data Sources**: 
   - Teams messages
   - OneDrive recent files
   - SharePoint updates

2. **Enhance Intelligence**:
   - Sentiment analysis on emails
   - Meeting preparation recommendations
   - Priority scoring for tasks

3. **Custom Prompts**:
   - Role-based briefings (executive vs. engineer)
   - Time-range filters (last 24h, this week)
   - Topic-based filtering (project-specific updates)

4. **Error Handling**:
   - Retry logic for Graph API calls
   - Graceful degradation when services are unavailable
   - User notifications for auth failures

## References

- [Lab 09 - Microsoft Graph Integration](./LAB09_DEVUI.md)
- [Agent Framework Documentation](https://github.com/microsoft/agent-framework)
- [Microsoft Graph API](https://learn.microsoft.com/graph)
- [DevUI Guide](../../README.md)

---

## Quick Reference Card

### 🚀 Start Workflow
```bash
python -m samples.m365_graph_devui.lab10_workflow
# Open: http://127.0.0.1:8094
```

### 📋 Input Schema
```json
{
  "user_prompt": "string",        // Your custom prompt
  "include_emails": true|false,   // Fetch emails?
  "include_calendar": true|false  // Fetch calendar?
}
```

### 🔀 Execution Paths

| Emails | Calendar | Path |
|--------|----------|------|
| ✅ | ✅ | init → emails → calendar → prompt → agent |
| ✅ | ❌ | init → emails → prompt → agent |
| ❌ | ✅ | init → calendar → prompt → agent |
| ❌ | ❌ | init → prompt → agent (empty briefing) |

### 🔧 Key Classes
- `WorkflowInput` - User input model (Pydantic)
- `M365Context` - Workflow state (dataclass)
- `Executor` - Base class for workflow steps
- `@handler` - Decorator for executor methods
- `Case` / `Default` - Conditional routing

### 🐛 Common Fixes
- **Type error**: Remove `from __future__ import annotations`
- **Duplicate edge**: Check for multiple Cases to same target
- **No tools**: Executors ≠ Agent Tools (use Events/Traces tabs)
- **Auth error**: Run Lab 09 device flow or set `GRAPH_ACCESS_TOKEN_OVERRIDE`

### 🎯 Best Practices
1. Use `Executor` classes, not `@executor` functions
2. Single mutable dataclass for state
3. Unparameterized `WorkflowContext` in handlers
4. Mark executors with descriptive names
5. Enable tracing for production (`LAB09_ENABLE_OTEL=true`)

