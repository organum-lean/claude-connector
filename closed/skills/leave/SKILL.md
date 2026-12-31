---
name: leave
description: Leave a question to the AI, which then certifies it itself. The answer says that no person did. Only you can type this.
argument-hint: NAME, or all
disable-model-invocation: true
---
This command is meant to be stopped before it reaches you, so something is wrong: the plugin's hook didn't run. Nothing was left to you. Don't certify anything. Tell the person to update the tool (`organum-claude` must be installed).
