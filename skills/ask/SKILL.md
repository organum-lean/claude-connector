---
name: ask
description: Turn what the person wants into an Organum challenge in Lean, ready for them to certify. In a folder with organum.toml, use it before you start on any new wish, also when the person just writes "make", "test", "find out", "improve" or "continue" and doesn't name Organum. Not for small talk or questions about the project.
argument-hint: what you want, in your own words
---
The person wants: $ARGUMENTS

Write it as an Organum challenge in this project. The organum skill has the rules.

1. Run `organum find` with the words that matter, and use the records and definitions that are there.
2. In a Lean file of the project, such as `NAME/Asked/YourName.lean` beside its other files, write one definition that gives a `Prop`, with one or two plain sentences above it that say exactly what the Lean says. Its inputs are what an answer has to provide. If the person wants to know whether something is so, take `(answer : Bool)` and ask for `answer = true ↔ ...`, since a plain statement could never be answered with no.
3. Look for answers that would satisfy the Lean but not the person: an empty list, a division by zero, a missing condition. Add what is needed, and say it in the sentences too.
   Lean can't tell what words mean: a sentence can say one thing and carry the label of another. If an answer brings text of its own, such as a policy, fix the exact wording where the person gave it, and tell them which words only they can judge.
4. Run `organum check`.
5. Tell the person, briefly: what you added that they didn't say, and what the Lean leaves open. Don't work out an answer or hint at one. Then ask them to type `/organum:certify NAME`, with the real name.

Don't certify it, and don't answer it before they have.

**If the wish is large**, such as "continue working on this and test how good it is", don't put all of it in one definition and don't start with the work. Say in a few lines which challenges it comes down to, and write the one that the others rest on. The next follow once it is certified.
**What Lean can't decide**, such as whether a text reads well, is measured. Then the challenge says what the measured record has to show: who or what judges, on which cases, and which figure counts. That is settled before anything is measured.
