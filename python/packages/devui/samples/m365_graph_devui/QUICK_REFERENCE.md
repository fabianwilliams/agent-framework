# DevUI Labs Quick Reference

## 🚀 Launch Commands

```bash
# Lab 9 - ChatAgent with Microsoft Graph tools
python -m samples.m365_graph_devui.lab09_hosted_service

# Lab 10 - Conditional workflow
python -m samples.m365_graph_devui.lab10_workflow

# DevUI against entire samples folder
uv run devui samples/m365_graph_devui --port 8094
```

## 📋 Lab Comparison

| Feature | Lab 9 (Agent + Tools) | Lab 10 (Workflow) |
|---------|----------------------|-------------------|
| **Pattern** | ChatAgent with registered tools | Executor-based workflow |
| **Control** | Agent decides autonomously | Explicit orchestration |
| **Conditional Logic** | Agent reasoning | Case/Default routing |
| **API Efficiency** | May call unneeded tools | Only executes requested paths |
| **DevUI Tabs** | Tools, Traces | Workflow, Events, Traces |
| **Best For** | Exploratory queries | Predictable workflows |

## 🎯 DevUI Tabs Guide

| Tab | Shows | Use When |
|-----|-------|----------|
| **Workflow** | Visual graph, executors, edges | Understanding structure, debugging routing |
| **Events** | Linear execution timeline | Tracking which executors ran in order |
| **Traces** | Deep telemetry spans | Performance analysis, debugging |
| **Tools** | Agent-registered tools | Seeing what agent can autonomously call |

### Key Insight: Executors ≠ Tools
- **Executors** (Lab 10): Orchestration steps, visible in Events/Workflow
- **Agent Tools** (Lab 9): Autonomous functions, visible in Tools tab

## 🛠️ Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `isinstance() arg 2 must be a type` | Remove `from __future__ import annotations` |
| `ValueError: Handler method parameter 'ctx'` | Switch from `@executor` to `Executor` classes |
| `EdgeDuplicationError` | Combine Cases with same target |
| `No executors in Tools tab` | Check Events/Traces instead (executors ≠ tools) |
| Graph auth failed | Update `GRAPH_ACCESS_TOKEN_OVERRIDE` in `.env` |

## 📝 Workflow Patterns

### ✅ Correct Executor Class Pattern
```python
class InitContextExecutor(Executor):
    @handler
    async def handle_input(self, workflow_input: WorkflowInput, ctx: WorkflowContext) -> None:
        await ctx.send_message(M365Context(...))
```

### ❌ Don't Use @executor Functions
```python
# This has type validation bugs!
@executor
async def init_context(workflow_input: dict) -> dict:
    return {"user_prompt": workflow_input["user_prompt"]}
```

## 🔧 Type Annotations

### ✅ Correct
```python
@handler
async def handle(self, context: M365Context, ctx: WorkflowContext) -> None:
    await ctx.send_message(context)
```

### ❌ Incorrect
```python
# Don't parameterize WorkflowContext!
@handler
async def handle(self, context: dict, ctx: WorkflowContext[dict]) -> None:
    pass
```

## 📊 Performance Benchmarks

| Scenario | Time | Notes |
|----------|------|-------|
| Lab 9 (both tools) | ~1.5-2s | Agent reasoning overhead |
| Lab 10 (both enabled) | ~1.5s | Deterministic execution |
| Lab 10 (email only) | ~1.2s | ✅ 20% faster |
| Lab 10 (calendar only) | ~0.5s | ✅ 67% faster |

**Optimization**: Conditional workflows skip unnecessary API calls!

## 🔍 Debugging Strategy

1. **Events Tab**: Did the right executors run in the right order?
2. **Traces Tab**: Where are the performance bottlenecks?
3. **Workflow Tab**: Is the conditional routing working as expected?
4. **Terminal**: Check for authentication errors or exceptions

## 📚 Documentation Index

- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Complete visual guide with screenshots
- [LAB10.md](./LAB10.md) - Detailed Lab 10 documentation
- [LAB09_SETUP.md](./LAB09_SETUP.md) - Microsoft Graph setup guide
- [LAB09_DEVUI.md](./LAB09_DEVUI.md) - Lab 9 DevUI guide
- [README.md](./README.md) - Project overview

## 🎓 Key Learnings

1. **Agent Tools vs Executors**: Tools = autonomous, Executors = orchestrated
2. **Type Annotations**: Keep them simple, avoid future imports
3. **Workflow Efficiency**: Conditional branching saves time and API calls
4. **DevUI Tabs**: Each serves a different debugging purpose
5. **State Management**: Single mutable dataclass beats multiple context types

## 🚦 When to Use What

### Use ChatAgent (Lab 9) When:
- User queries are exploratory
- Agent should decide autonomously
- Tools are independent and stateless
- You want flexibility over performance

### Use Workflow (Lab 10) When:
- Execution path should be deterministic
- You need conditional logic (if/else)
- Performance optimization matters
- Data collection has dependencies
- You need explicit orchestration control

---

**Pro Tip**: Start with Lab 9 for prototyping, migrate to Lab 10 for production workflows! 🚀
