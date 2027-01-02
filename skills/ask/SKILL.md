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
4. Settle who will answer. Take "the person or their own AI", and don't ask about it. Take "anyone" only if the person said that others will answer, or asked for the full attack. Write it as the last sentence but one above the definition: "Meant to be answered by the person or their own AI." or "Meant to be answered by anyone.", so that the person sees it.
   Run `organum check`.
5. Have it attacked before the person sees it: start the agent `organum:attack` with the person's wish in their own words, who will answer, the challenge's name and the project's folder. Tell it nothing else, above all not what you worry about or why you wrote it so. If you can't start agents, say so to the person and go on.
6. Look at each fault under STOP yourself. Three reasons stop a challenge: it accepts something wrong, it refuses something right, or it can't be carried out. Repair those, and what isn't true leave out. Everything else is a note. Don't build anything against what stands under TRUST: write it above the definition as "Lean doesn't check, and has to be trusted: ...".
   - Answered by the person or their own AI: **one round.** After a repair run `organum check`, and show with an example in Lean that the fault is gone.
   - Answered by anyone: after a repair run `organum check` and have it attacked once more, with the faults of the first round. **Two rounds at most.**

   Then the person decides, with what is still open in front of them. Don't start another round unless they ask for it.
7. Tell the person, in about five short lines of plain words: what you added that they didn't say, what only they can judge, one example that is accepted and one that is refused (made up, and never a hint at the answer), and every fault that is still open. What has to be trusted stands above the definition, and they see it when they certify. Don't list what you repaired.

   Then ask them to type `/organum:certify`. If several challenges wait, give the real name with it: `/organum:certify NAME`. Once they said yes, you hear it and go on with the answer. Don't work out an answer or hint at one.

Don't certify it, and don't answer it before they have. They may certify it with faults open, or tell you to leave the attack out: that is theirs to decide. If they want something changed after they saw it, change that and nothing else. If a challenge that was meant for the person or their own AI is later to be answered by anyone, it needs the full attack and a new certification.

**One wish, one challenge.** If it asks for a proof and a measurement, or for several things that could be answered one without the other, such as "continue working on this and test how good it is", write several. Don't put all of it in one definition and don't start with the work. Say in a few lines which challenges it comes down to, and write the one that the others rest on. The next follow once it is certified.
**What Lean can't decide**, such as whether a text reads well, is measured. Then the challenge says what the measured record has to show: who or what judges, on which cases, and which figure counts. That is settled before anything is measured.
