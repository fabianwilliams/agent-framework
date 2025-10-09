# 📖 M365 DevUI Labs - Documentation Index

## 🎯 Start Here

New to M365 DevUI Labs? **Start with the visual walkthrough:**

### 📊 [**DEVUI_WALKTHROUGH.md**](./DEVUI_WALKTHROUGH.md) ⭐ 
> **Complete visual guide showing Lab 9→10 journey with 7 screenshots**  
> Covers: Tools/Events/Traces tabs, challenges faced, debugging strategies, performance insights

---

## 📚 All Documentation

### Quick Access
| Document | Purpose | When to Read |
|----------|---------|--------------|
| [**QUICK_REFERENCE.md**](./QUICK_REFERENCE.md) | Fast lookup card | Need quick command/pattern/fix |
| [**README.md**](./README.md) | Project overview | First visit to repo |
| [**DEVUI_WALKTHROUGH.md**](./DEVUI_WALKTHROUGH.md) | Visual journey Lab 9→10 | Want full understanding |
| [**LAB10.md**](./LAB10.md) | Lab 10 technical details | Building workflows |
| [**LAB09_SETUP.md**](./LAB09_SETUP.md) | Microsoft Graph setup | Setting up Graph API |
| [**LAB09_DEVUI.md**](./LAB09_DEVUI.md) | Lab 9 DevUI guide | Understanding agents + tools |

---

## 🚀 Learning Paths

### Path 1: Quick Start (30 minutes)
1. Read [README.md](./README.md) - Overview
2. Check [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Commands
3. Run Lab 9: `python -m samples.m365_graph_devui.lab09_hosted_service`
4. Explore DevUI at http://127.0.0.1:8094

### Path 2: Deep Dive (2 hours)
1. [LAB09_SETUP.md](./LAB09_SETUP.md) - Setup Graph API
2. [LAB09_DEVUI.md](./LAB09_DEVUI.md) - Understand Lab 9
3. [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Full journey
4. [LAB10.md](./LAB10.md) - Build workflows
5. Experiment with both labs

### Path 3: Troubleshooting (As Needed)
1. Error occurs → [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) error table
2. Not found → [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) Challenges section
3. Still stuck → Check screenshots to verify expected behavior

---

## 🔍 Find by Topic

### Authentication & Setup
- [LAB09_SETUP.md](./LAB09_SETUP.md) - Complete Graph API setup
- [README.md](./README.md) - `.env` configuration
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Auth troubleshooting

### ChatAgent + Tools (Lab 9)
- [LAB09_DEVUI.md](./LAB09_DEVUI.md) - Lab 9 concepts
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Lab 9 section with screenshots
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Agent vs workflow decision

### Workflows (Lab 10)
- [LAB10.md](./LAB10.md) - Complete Lab 10 documentation
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Lab 10 section with visuals
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Workflow patterns

### DevUI Features
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Full DevUI deep dive
  - Events tab explanation
  - Traces tab walkthrough
  - Tools tab vs executors
  - Workflow graph visualization

### Common Errors
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Error table
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Challenges section
  - `isinstance() arg 2 must be a type`
  - `@executor` vs `Executor` pattern
  - Duplicate edge errors
  - Type annotation issues

### Performance Optimization
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Performance insights
- [LAB10.md](./LAB10.md) - Conditional branching benefits
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Benchmarks table

### Best Practices
- [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) - Best practices section
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Code patterns (do/don't)
- [LAB10.md](./LAB10.md) - Architecture patterns

---

## 📸 Screenshot Gallery

All screenshots are in the [`images/`](./images/) folder:

### Lab 9 Screenshots
- [`lab9_whatsInmyInbox_tools.png`](./images/lab9_whatsInmyInbox_tools.png) - Tools tab showing agent-registered tools
- [`lab9_whatsInmyInbox_trace.png`](./images/lab9_whatsInmyInbox_trace.png) - Traces tab with telemetry

### Lab 10 Screenshots - Full Mode (Email + Calendar)
- [`lab10_workflows_input.png`](./images/lab10_workflows_input.png) - Input form with both checkboxes
- [`lab10_workflows_events.png`](./images/lab10_workflows_events.png) - Events tab execution timeline
- [`lab10_workflows_traces.png`](./images/lab10_workflows_traces.png) - Traces with performance metrics

### Lab 10 Screenshots - Calendar Only
- [`lab10_workflows_calonly_input.png`](./images/lab10_workflows_calonly_input.png) - Calendar-only input
- [`lab10_workflows_calonly_events.png`](./images/lab10_workflows_calonly_events.png) - Skipped email collection

---

## 🛠️ Quick Commands

```bash
# Lab 9 - ChatAgent with tools
python -m samples.m365_graph_devui.lab09_hosted_service

# Lab 10 - Conditional workflow
python -m samples.m365_graph_devui.lab10_workflow

# DevUI against all samples
uv run devui samples/m365_graph_devui --port 8094

# Test Graph token
python test_graph_token.py --token <your_token>
```

---

## 📊 Key Comparisons

### Lab 9 vs Lab 10

| Aspect | Lab 9 | Lab 10 |
|--------|-------|--------|
| **Pattern** | ChatAgent + Tools | Executor Workflow |
| **Control** | Agent decides | You decide |
| **Best For** | Exploration | Production |
| **DevUI Tabs** | Tools, Traces | Workflow, Events, Traces |
| **Performance** | ~1.5-2s | ~0.5-1.5s |

See [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) for complete comparison.

### DevUI Tabs

| Tab | Shows | Use For |
|-----|-------|---------|
| Workflow | Visual graph | Structure understanding |
| Events | Execution timeline | Order verification |
| Traces | Deep telemetry | Performance analysis |
| Tools | Agent tools | Agent autonomy |

See [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) for detailed explanations.

---

## 🎓 What You'll Learn

### From Lab 9:
- ✅ ChatAgent with Microsoft Graph tools
- ✅ Agent autonomous decision-making
- ✅ Tools tab usage
- ✅ Telemetry and tracing

### From Lab 10:
- ✅ Executor-based workflows
- ✅ Conditional branching (Case/Default)
- ✅ State management with dataclasses
- ✅ Events and Workflow tabs
- ✅ Performance optimization

### From Challenges:
- ✅ Type annotation gotchas
- ✅ Framework limitations
- ✅ Debugging strategies
- ✅ Best practices

---

## 🤔 Common Questions

### "Where do I start?"
→ [README.md](./README.md) for overview, then [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) for commands

### "How do I set up Graph API?"
→ [LAB09_SETUP.md](./LAB09_SETUP.md) has complete setup instructions

### "What's the difference between Lab 9 and Lab 10?"
→ [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) section "Lab 9 vs Lab 10"

### "Why don't my executors show in Tools tab?"
→ Executors ≠ Tools! See [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) "DevUI Features Deep Dive"

### "I'm getting isinstance() error"
→ [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) error table or [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) Challenge 1

### "Which pattern should I use?"
→ [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) "When to Use What" section

### "How can I optimize performance?"
→ [DEVUI_WALKTHROUGH.md](./DEVUI_WALKTHROUGH.md) Performance Insights + Lab 10 conditional branching

---

## 🔗 External Resources

- [Agent Framework GitHub](https://github.com/microsoft/agent-framework)
- [Microsoft Graph API Docs](https://learn.microsoft.com/graph)
- [DevUI Main README](../../README.md)
- [Repository Guidelines](../../AGENTS.md)

---

## 📝 Contributing

Found an issue? Have suggestions?
1. Check existing docs for solutions
2. Review screenshots to verify expected behavior
3. Document new patterns in appropriate file
4. Submit PR with updates

---

**Last Updated**: Lab 10 workflow implementation with full visual documentation  
**Git Branch**: `m365agentsdevui`  
**Status**: ✅ Complete and pushed to GitHub

---

<div align="center">

### 🚀 Ready to Get Started?

**[📊 Start with the Visual Walkthrough](./DEVUI_WALKTHROUGH.md)**

Or jump to:  
[Quick Reference](./QUICK_REFERENCE.md) | [Setup Guide](./LAB09_SETUP.md) | [Lab 10 Docs](./LAB10.md)

</div>
