# Organum in Claude Code

Say what you want in plain words, certify the Lean that asks for it, and have every answer checked, without leaving
[Claude Code](https://code.claude.com/docs), in the terminal or in VS Code.

## Install

1. Install the [organum tool](https://github.com/organum-lean/organum-tool#install). It does the work; this repository only connects Claude Code to it.
2. Open a new terminal, so that Claude Code finds the tool, start Claude Code and type:

```
/plugin install organum --marketplace organum-lean/claude-connector
```

3. Open the folder of an Organum project, or make one with `organum new NAME`.

## What you type

| You type | What happens |
| --- | --- |
| `/organum:ask find me a pond where frogs are always heard` | Claude writes the challenge in Lean, and says what it added |
| `/organum:certify LivelyPond` | you read the words, the Lean and the records |
| `/organum:certify LivelyPond yes` | you certify exactly what you were shown |
| `/organum:record spring` | you see data Claude brought in: its rows, its source, and whether an AI read it |
| `/organum:record spring yes` | exactly what you were shown becomes a record |
| `/organum:check` | Claude runs the check and says in plain words what holds |

You can also just talk. If you ask for something new without a command, Claude is told to write the challenge first. When Claude finishes and the project changed, `organum check` runs by itself, and Claude is sent back to whatever fails.

Before you see a challenge, a second Claude that had no part in writing it tries to break it. Only three things are repaired first: it accepts something wrong, it refuses something
right, or it can't be carried out. Normally that is one light check, since you or your own AI will answer, and what has to be trusted is
written into the challenge. If others will answer, say so, or ask for the full attack: it takes at most two rounds. Then you decide, with what is still open in front of you. This uses up part of your Claude limit; say "without the attack" to leave it out.
It finds faults, and can't show that there are none.

Certifying is yours: Claude never receives that command. This stops mistakes and habits. It is no lock, since a program that runs under your account can do what
you can. The [guide](https://github.com/organum-lean/organum-tool/blob/main/GUIDE.md#use-it-with-claude-code) says more.

## A closed project

`organum-closed` is a second plugin, for one project only. In it, Claude has nothing but Organum's own tools, each use is written down, and tables stay hidden until you certified what is asked about them.
The [guide](https://github.com/organum-lean/organum-tool/blob/main/GUIDE.md#a-closed-project) says how to switch it on and what it can't do.

## See what an answer rests on

Ask Claude to show you its answer. It opens in your browser, and each sentence that Organum confirms opens a panel with its range, what it assumes and the records it
rests on, with links to where they came from. A record marked as wrong is red, with what falls with it. The page is a file in the project (`.organum/answer.html`),
needs no server and loads nothing from the internet. It shows how things stood when it was made: after a correction, ask Claude to show the answer again.

## Keep answers inside Claude Code

`organum-panel` is a third plugin, a mod for Claude Code. In an Organum project, a sentence that Claude links to a statement is drawn as `organum show --text` gives it back.
Click it, and a pane titled Organum shows the sentence, its state, what it assumes, the records it rests on with where they came from, and the Lean. A record marked as wrong
is red, with what falls with it. Outside an Organum project it does nothing.

```
/plugin install organum-panel@organum
```

It needs the organum tool and [uv](https://docs.astral.sh/uv/), and a Claude Code that runs mods; it was made with version 2.1.358.
In VS Code the pane stands beside the chat only if the chat is at least 800 pixels wide, and otherwise above the prompt box.

While `organum` is being asked, or if it fails, there is no check mark. When the last check is too old, the mod runs `organum check` once Claude is done.
**In a closed project it never does that by itself**, since a check builds Lean that Claude may have written: you get a button, `Run organum check`, which only you can press.
The mod counts a project as closed once `organum-closed` has ever been on in it (the file `.organum/closed`). It only draws: Claude gets no tool, command or text from it.

The page below stays the way to share an answer.

## Which version of the tool it needs

The connector and the tool speak a small language of their own, and each version of it has a number. This connector speaks **1**, as `hooks/hooks.json` says, and the closed one **2**.
If your tool doesn't know that number, Claude Code tells you which of the two to update, and nothing is certified until then.

## For whoever changes this

`skills/` holds what Claude is told, `agents/` what the second Claude is told, `hooks/hooks.json` what Claude Code sends to the tool. The answers come from
[claude_code.py](https://github.com/organum-lean/organum-tool/blob/main/organum/claude_code.py) in the tool. If you change what is sent there, raise the number in both.
`claude plugin test view` tests the mod, with a stand-in for the engine and for `organum`. `python test.py` tries the real thing: it needs the tool and `claude` installed, but no account. `view/` draws the page, only from what `organum` says, and `python view/test.py` needs
neither of the two.

The Python files have one layout, which GitHub checks: `pipx run ruff==0.17.8 format .` makes it, and `pipx run ruff==0.17.8 check .` finds common mistakes.
