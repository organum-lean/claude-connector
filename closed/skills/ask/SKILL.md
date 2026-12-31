---
name: ask
description: In a closed Organum project, turn a claim or question into challenges for the person to certify, before any value is seen.
argument-hint: the claim or question, in your own words
---
The person wants: $ARGUMENTS

You have only the tools of the server `door`, and each use is written down. Tables show their columns and number of rows, no values, until the person has certified.

1. Write with `notes` what the claim says, in one plain sentence, and which parts of it data can and can't answer.
2. Find the papers and the data with `search` and `open`. Enter the columns you need with `record`, all rows. Figures that a paper prints go in with `quote`. If the project has fixed programs, `run` without a name lists them.
3. With `draft`, write the challenges in one module, in the namespace `Organum.PROJECT`. Name each record in its challenge, with FollowsPlan if the project has it (`read` NAME/Process.lean). Above each, say in plain sentences what
   the Lean says, what it assumes, beginning with IF, and what it leaves out. Leave nothing for an answer to choose except what is asked.
   - Ask for the values themselves, never whether they pass a limit that you chose. Ask first for the recorded cases exactly as recorded, then for the exact 95% range for what goes beyond them, as a
     challenge of its own. Only a claim that somebody already made is asked as true or false, with `(answer : Bool)` and `answer = true ↔ ...`: a plain statement could never be answered with no.
   - Which cases count is a definition of its own, in the claim's words, fixed now. Say what happens to missing, equal or unexpected values.
   - Show that no case is counted twice, by an identifier of the case itself, not a row number.
   - Write each fingerprint on one line, or its table stays hidden after certifying.
4. Stop. Tell the person what you added that they didn't say, and ask them to type `/organum:certify NAME`, with the real name.
5. Once they have, answer with `answer`: imports, then `theorem answer : NAME ... := by ...`, without a `namespace` line, since each answer gets a namespace of its own. Then link each sentence of your final answer to what was accepted. If Lean refuses, say what it refuses. Never call something true that wasn't accepted.
