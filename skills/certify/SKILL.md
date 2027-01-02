---
name: certify
description: Read a challenge and say that its Lean asks for what you meant. Only you can type this.
argument-hint: NAME, if several wait
disable-model-invocation: true
---
If a hook says beside this text that the person just certified something, go on with that, and leave out the rest of this.

Otherwise this command was meant to be stopped before it reached you, so something is wrong: the plugin's hook didn't run. Nothing was certified. Don't certify anything. Tell the person to update the tool (`organum-claude` must be installed), or to run `organum certify $ARGUMENTS` in a terminal of their own.
