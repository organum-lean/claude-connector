---
name: record
description: Look at data that is waiting, and enter it as a record. Only you can type this.
argument-hint: NAME
disable-model-invocation: true
---
This command is meant to be stopped before it reaches you, so something is wrong: the plugin's hook didn't run. Nothing was entered. Tell the person to update the tool (`organum-claude` must be installed), or to run `organum record $ARGUMENTS` in a terminal of their own. If the tool's check found something in the data, only the person can say why it is right as it is. Never suggest a reason for `--despite` that you don't know to be true.
