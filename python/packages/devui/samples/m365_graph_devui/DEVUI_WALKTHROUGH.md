# Microsoft 365 DevUI Labs - Complete Walkthrough

> **📊 A Visual Journey Through Agent Framework + Microsoft Graph Integration**  
> This guide walks through the evolution from simple agents (Lab 9) to complex conditional workflows (Lab 10), demonstrating DevUI's powerful visualization and debugging capabilities.

---

## 🎯 What This Guide Covers

This walkthrough demonstrates:
- **Lab 9**: ChatAgent with Microsoft Graph tools (emails/calendar)
- **Lab 10**: Conditional workflow orchestration with intelligent branching
- **DevUI Tabs**: Tools, Events, Traces - what they show and when to use them
- **Common Challenges**: Type annotations, framework limitations, debugging strategies

---

## 📚 Table of Contents

1. [Lab 9: Microsoft Graph ChatAgent](#lab-9-microsoft-graph-chatagent)
2. [Lab 10: Conditional Workflow](#lab-10-conditional-workflow)
3. [DevUI Features Deep Dive](#devui-features-deep-dive)
4. [Challenges & Solutions](#challenges--solutions)
5. [Best Practices](#best-practices)

---

## Lab 9: Microsoft Graph ChatAgent

### Overview
Lab 9 demonstrates a **ChatAgent** with registered tools that can access Microsoft 365 data. The agent autonomously decides when to call tools based on user queries.

### Architecture
```
User Query → ChatAgent → Tool Selection → Graph API → Response
```

### Example: "What's in my inbox?"

When you ask the agent about your inbox, it:
1. Recognizes the need for email data
2. Calls the `get_my_emails_today` tool
3. Receives the email list from Microsoft Graph
4. Formats a response with the results

#### Tools Tab - Lab 9
![Lab 9 Tools](./images/lab9_whatsInmyInbox_tools.png)

**What you see:**
- ✅ **Tool Definitions**: `get_my_emails_today` and `get_my_calendar_today` are registered
- ✅ **Tool Calls**: The agent autonomously called `get_my_emails_today`
- ✅ **Parameters**: Shows the tool was called with correct Graph API filters
- ✅ **Results**: Tool returned 10 emails from today

**Key Insight**: The Tools tab shows **agent-registered tools** - functions the ChatAgent can autonomously invoke. This is different from workflow executors.

#### Traces Tab - Lab 9
![Lab 9 Traces](./images/lab9_whatsInmyInbox_trace.png)

**What you see:**
- 🔍 **Span Hierarchy**: Parent request → Agent reasoning → Tool execution → Response
- ⏱️ **Timing Data**: Total execution time and per-operation breakdowns
- 📝 **Message Flow**: Complete conversation history with system prompts
- 🔧 **Tool Telemetry**: Detailed trace of the Graph API call

**Key Insight**: Traces provide deep telemetry for debugging performance and understanding execution flow.

### Lab 9 Code Pattern
```python
# Register tools with the agent
agent = ChatAgent(
    name="M365Agent",
    tools=[get_my_emails_today, get_my_calendar_today],
    # Agent decides when to call tools
)
```

---

## Lab 10: Conditional Workflow

### Overview
Lab 10 introduces **workflow orchestration** - explicit, conditional execution paths that intelligently collect only the data you request.

### Architecture Evolution

#### The Problem with Lab 9
❌ **Lab 9 Limitation**: The agent always has access to both tools, but you might only want emails OR calendar, not both. The agent decides, you don't control it precisely.

#### The Lab 10 Solution
✅ **Lab 10 Conditional Workflow**: You explicitly choose what to collect:
- `include_emails: true/false`
- `include_calendar: true/false`

The workflow **only executes the paths you need**, saving API calls and processing time.

### Workflow Execution Paths

```
                    ┌─────────────┐
                    │ User Input  │
                    │ (checkboxes)│
                    └──────┬──────┘
                           │
                    ┌──────▼──────────┐
                    │  init_context   │
                    └────────┬─────────┘
                             │
                      ┌──────▼──────┐
                      │ If emails?  │
                      └──┬──────┬───┘
                   Yes   │      │   No
                    ┌────▼──┐   │
                    │collect│   │
                    │emails │   │
                    └───┬───┘   │
                        │       │
                     ┌──▼───────▼─────┐
                     │ If calendar?   │
                     └───┬────────────┘
                         │ Yes/No
                    ┌────▼────────┐
                    │   collect   │
                    │  calendar   │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │build_prompt │
                    └──────┬──────┘
                           │
                    ┌──────▼──────────┐
                    │ SUMMARY_AGENT   │
                    └─────────────────┘
```

### Example 1: Both Email and Calendar (Default)

#### Input
![Lab 10 Both Input](./images/lab10_workflows_input.png)

**What you see:**
- ✅ `include_emails: true`
- ✅ `include_calendar: true`
- 📝 Custom prompt: "Summarize today's Microsoft 365 updates."

#### Events
![Lab 10 Both Events](./images/lab10_workflows_events.png)

**What you see:**
- 🔄 **Workflow Started** (`8:19:42 AM`)
- ✅ **init_context** completed → initialized with user preferences
- ✅ **collect_emails** completed → fetched 10 emails
- ✅ **collect_calendar** completed → fetched 3 calendar events
- ✅ **build_prompt** completed → assembled final prompt
- ✅ **Workflow Completed** - full execution in ~1.5 seconds

**Key Insight**: Events show the **linear execution flow** - which executors ran and in what order.

#### Traces
![Lab 10 Both Traces](./images/lab10_workflows_traces.png)

**What you see:**
- 📊 **Complete Trace Timeline**: Visual representation of execution flow
- ⚡ **Performance Metrics**: 
  - `collect_emails`: ~1.03s (Graph API call)
  - `collect_calendar`: ~261ms (Graph API call)
  - `build_prompt`: <1ms (string assembly)
- 🔗 **Message Passing**: Each executor's input/output context
- 📈 **Edge Group Processing**: Conditional routing decisions

**Key Insight**: Traces provide performance analysis and help identify bottlenecks.

### Example 2: Calendar Only

#### Input
![Lab 10 Calendar Only Input](./images/lab10_workflows_calonly_input.png)

**What you see:**
- ❌ `include_emails: false`
- ✅ `include_calendar: true`
- 📝 Custom prompt: "summarize my calendar entries for today only"

#### Events
![Lab 10 Calendar Only Events](./images/lab10_workflows_calonly_events.png)

**What you see:**
- 🔄 **Workflow Started** (`8:19:12 AM`)
- ✅ **init_context** completed
- ⏭️ **collect_emails** SKIPPED (not in event log!)
- ✅ **collect_calendar** completed
- ✅ **build_prompt** completed
- ✅ **Workflow Completed**

**Key Insight**: The workflow **intelligently skipped** the email collection step, saving ~1 second and an unnecessary Graph API call!

### Lab 10 Code Pattern
```python
# Conditional routing with Case/Default
workflow = (
    WorkflowBuilder()
    .set_start_executor(init_context)
    .add_switch_case_edge_group(
        init_context,
        [
            Case(
                condition=lambda ctx: ctx.include_emails,
                target=collect_emails
            ),
            Default(target=collect_calendar)
        ]
    )
    # ... more conditional logic
    .build()
)
```

---

## DevUI Features Deep Dive

### When to Use Each Tab

| Tab | Purpose | Best For |
|-----|---------|----------|
| **Workflow** | Visual graph of executors and edges | Understanding flow structure, debugging routing |
| **Events** | Linear execution timeline | Tracking which executors ran, order verification |
| **Traces** | Deep telemetry with spans | Performance analysis, debugging issues |
| **Tools** | Agent-registered tools | Seeing agent autonomy, tool call history |

### Tools Tab - The Key Difference

**❓ Why are Lab 10 executors NOT in the Tools tab?**

Because they're **executors** (orchestration steps), not **agent tools** (autonomous functions).

| Executors (Lab 10) | Agent Tools (Lab 9) |
|-------------------|---------------------|
| ✅ Deterministic execution | ❌ Non-deterministic (agent decides) |
| ✅ Explicit control flow | ❌ Agent autonomy |
| ✅ Conditional logic | ❌ All tools always available |
| ✅ Visible in Events/Traces | ✅ Visible in Tools tab |
| ✅ Shows in Workflow graph | ❌ Not in workflow graph |

**Use executors when**: You need predictable, orchestrated workflows  
**Use agent tools when**: You want the agent to decide autonomously

---

## Challenges & Solutions

### Challenge 1: `isinstance() arg 2 must be a type` Error

**The Problem:**
```python
from __future__ import annotations  # ❌ This breaks the framework!

@handler
async def handle(self, input: WorkflowInput, ctx: WorkflowContext[dict]) -> None:
    # TypeError: isinstance() arg 2 must be a type, a tuple of types, or a union
```

**Root Cause:** 
- PEP 563 (`from __future__ import annotations`) stores annotations as strings
- Agent Framework's `@handler` decorator needs actual type objects for validation
- The string `"WorkflowContext[dict]"` can't be used with `isinstance()`

**The Solution:**
```python
# ✅ Remove the future import
# from __future__ import annotations  # DELETE THIS

@handler
async def handle(self, input: WorkflowInput, ctx: WorkflowContext) -> None:
    # Works! No type parameter needed
```

**Lessons Learned:**
1. Don't use `from __future__ import annotations` with agent_framework
2. Use unparameterized `WorkflowContext` in handlers
3. Let the framework infer types from message passing

---

### Challenge 2: `@executor` vs `Executor` Class Pattern

**The Problem:**
```python
# ❌ This pattern has type validation bugs
@executor
async def init_context(workflow_input: dict) -> dict:
    return {"user_prompt": workflow_input["user_prompt"]}
```

**The Error:**
```
ValueError: Handler method parameter 'ctx' must be annotated as WorkflowContext
```

**The Solution:**
```python
# ✅ Use Executor classes with @handler methods
class InitContextExecutor(Executor):
    @handler
    async def handle_input(self, workflow_input: WorkflowInput, ctx: WorkflowContext) -> None:
        await ctx.send_message(M365Context(...))
```

**Why It Works:**
- Executor classes follow the proven pattern from framework samples
- `@handler` decorator validation works correctly with class methods
- Better encapsulation and testability

---

### Challenge 3: Duplicate Edge Error

**The Problem:**
```python
# ❌ Creates duplicate edges!
.add_switch_case_edge_group(
    init_context,
    [
        Case(condition=lambda ctx: ctx.include_emails and ctx.include_calendar, 
             target=collect_emails),
        Case(condition=lambda ctx: ctx.include_emails and not ctx.include_calendar,
             target=collect_emails),  # Duplicate! Same target twice
        Default(target=collect_calendar)
    ]
)
```

**The Error:**
```
EdgeDuplicationError: Duplicate edge detected: init_context->collect_emails
```

**The Solution:**
```python
# ✅ Combine conditions or use simpler logic
.add_switch_case_edge_group(
    init_context,
    [
        Case(condition=lambda ctx: ctx.include_emails,  # Any email request
             target=collect_emails),
        Default(target=collect_calendar)  # Otherwise calendar
    ]
)
```

**Lesson:** Each `source→target` edge must be unique. Combine Cases with overlapping targets.

---

### Challenge 4: Overly Complex Workflow

**The Problem (First Attempt):**
- 8 executors (init, collect_emails, collect_calendar, merge_emails, merge_calendar, email_only_prompt, calendar_only_prompt, build_prompt)
- 4 dataclass types (InitialContext, EmailContext, CalendarContext, FullContext)
- Separate merge logic and prompt builders
- Still collected unwanted data!

**The Solution (Simplified):**
- **4 executors only** (init, collect_emails, collect_calendar, build_prompt)
- **1 dataclass** (M365Context) for all state
- **Smart prompt builder** that checks flags and only includes requested sections
- **Proper conditional skipping** of executors

**Before:**
```python
# ❌ Complex merge pattern
init → emails → merge_calendar → full_context → build_prompt
init → calendar → merge_emails → full_context → build_prompt
```

**After:**
```python
# ✅ Simple linear flow with conditional branches
init → [emails if requested] → [calendar if requested] → build_prompt
```

---

## Best Practices

### 1. Workflow Design Patterns

✅ **DO:**
- Use a single mutable dataclass for workflow state
- Add fields with defaults: `emails: str = ""`
- Use descriptive executor IDs for debugging
- Combine conditions when edges have the same target

❌ **DON'T:**
- Create multiple context dataclasses for each step
- Use `@executor` functions (use `Executor` classes)
- Add `from __future__ import annotations`
- Create duplicate edges to the same target

### 2. Type Annotations

✅ **DO:**
```python
@handler
async def handle(self, context: M365Context, ctx: WorkflowContext) -> None:
    await ctx.send_message(context)
```

❌ **DON'T:**
```python
@handler
async def handle(self, context: dict, ctx: WorkflowContext[dict]) -> None:
    # Type parameter not needed and may cause issues
```

### 3. Debugging Strategy

1. **Events Tab**: Verify execution order and which executors ran
2. **Traces Tab**: Check timing and identify performance bottlenecks
3. **Workflow Tab**: Validate conditional routing logic visually
4. **Tools Tab**: Only for agent-registered tools, not executors

### 4. Graph API Integration

✅ **DO:**
- Cache the GraphServiceClient instance
- Handle auth failures gracefully
- Set `GRAPH_ACCESS_TOKEN_OVERRIDE` for quick testing
- Use device code flow for production

❌ **DON'T:**
- Create new Graph client on every request
- Assume auth is always valid
- Hard-code tokens in source

---

## Performance Insights

### Lab 9 (Agent with Tools)
- **Total Time**: ~1.5s - 2s
- **Agent Reasoning**: ~200-500ms
- **Tool Execution**: ~1s (Graph API)
- **Response Generation**: ~200-300ms

**Bottleneck**: Agent must always reason about which tool to use, even if it's obvious.

### Lab 10 (Workflow)
- **Total Time (both)**: ~1.5s
- **Total Time (email only)**: ~1.2s ✅ 20% faster
- **Total Time (calendar only)**: ~0.5s ✅ 67% faster
- **init_context**: <10ms
- **collect_emails**: ~1s
- **collect_calendar**: ~250ms
- **build_prompt**: <1ms

**Optimization**: Skipping unnecessary executors saves significant time!

---

## Summary: Lab 9 vs Lab 10

| Aspect | Lab 9 (Agent + Tools) | Lab 10 (Workflow) |
|--------|----------------------|-------------------|
| **Control** | Agent decides autonomously | Explicit orchestration |
| **Flexibility** | Tools always available | Conditional execution |
| **Performance** | Consistent ~1.5-2s | 0.5s - 1.5s (optimized) |
| **Debugging** | Tools tab shows calls | Events/Traces show flow |
| **Use Case** | Exploratory queries | Predictable workflows |
| **API Calls** | May call unnecessary tools | Only calls what's needed |

---

## Next Steps

### Extend Lab 9 (Agent)
- Add more Graph API tools (Teams, OneDrive, SharePoint)
- Implement RAG pattern with vector search
- Add approval workflows for sensitive operations

### Extend Lab 10 (Workflow)
- Parallel execution with fan-out/fan-in
- Error handling and retry logic
- Scheduled execution (cron-like triggers)
- Multi-agent collaboration workflows

### Production Readiness
- [ ] Implement comprehensive error handling
- [ ] Add authentication refresh logic
- [ ] Set up production telemetry pipeline
- [ ] Create automated tests for workflows
- [ ] Document Graph API rate limits
- [ ] Add caching layer for Graph responses

---

## Resources

- [Lab 9 Setup Guide](./LAB09_SETUP.md)
- [Lab 9 DevUI Guide](./LAB09_DEVUI.md)
- [Lab 10 Documentation](./LAB10.md)
- [Agent Framework Docs](https://github.com/microsoft/agent-framework)
- [Microsoft Graph API](https://learn.microsoft.com/graph)

---

## Troubleshooting Quick Reference

| Error | Cause | Solution |
|-------|-------|----------|
| `isinstance() arg 2 must be a type` | `from __future__ import annotations` | Remove the import |
| `ValueError: Handler method parameter 'ctx'` | Using `@executor` functions | Switch to `Executor` classes |
| `EdgeDuplicationError` | Multiple Cases to same target | Combine conditions |
| `No tools in Tools tab` | Executors ≠ Agent tools | Check Events/Traces instead |
| `Graph auth failed` | Token expired/invalid | Rerun device flow or update token |

---

**Built with ❤️ using Agent Framework + DevUI**  
*Microsoft 365 integration made simple through intelligent workflows*
