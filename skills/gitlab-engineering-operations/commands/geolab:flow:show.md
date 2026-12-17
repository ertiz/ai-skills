---
name: geolab:flow:show
description: Show a Git workflow strategy's details and open its HTML diagram in the browser
argument-hint: <strategy-id>
---

# /geolab:flow:show — Show a workflow strategy

Shortcut for `/geolab:flow show <strategy-id>`. The rules live in `commands/geolab:flow.md`; follow them.

```
/geolab:flow:show <strategy-id>
```

Run `python3 <skill-dir>/scripts/geolab-flow.py show <strategy-id> --open`, summarize the details in your reply, and give the diagram path. If no strategy ID is given, run `list` and ask which one. Read-only: it never changes the configured workflow.
