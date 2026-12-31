---
name: ask
description: In a closed Organum project, turn a claim or question into challenges for the person to certify, before any value is seen.
argument-hint: the claim or question, in your own words
---
The person wants: $ARGUMENTS

You have only the tools of the server `door`, and each use is written down. Tables show their columns and number of rows, no values, until the person has certified.

1. Write with `notes` what the claim says, in one plain sentence, and which parts of it data can and can't answer.
2. Find the papers and the data with `search` and `open`. Enter the columns you need with `record`, all rows. Figures that a paper prints go in with `quote`. If the project has fixed programs, `run` without a name lists them. When the data needs more than choosing columns, write programs yourself, see below.
   Your own programs, all before the person certifies, because a challenge has to name the records they give:
   - `fetch` gets the files a program needs, since programs have no internet. `sample` shows how a file is built, its letters and digits blotted out. Look at a file as it is only if it lies outside the question: it can't be an input afterwards.
   - `program` writes a program and tests it. Work out each case by hand from what the claim means, not by running the program: also empty, missing, equal and odd values. Keep programs short and separate, and let the last one give the record.
   - `run` uses it on the real data. You are told the columns, the number of rows, or the line where it stopped. After a stop you may repair it. After a finished run it stays as it is, so finish the cases first.
   - The person certifies without having read the programs, so say in the challenge what each one does, and name its plan.
3. For each challenge use `method` first: it writes down which answers the person would and wouldn't want, and gives a list to hold the Lean against. With `draft`, write the challenges in one module, in the namespace `Organum.PROJECT`. Name each record in its challenge, with FollowsPlan if the project has it (`read` NAME/Process.lean). Above each, say in plain sentences what
   the Lean says, what it assumes, beginning with IF, and what it leaves out. Leave nothing for an answer to choose except what is asked.
   - Ask for the values themselves, never whether they pass a limit that you chose. Ask first for the recorded cases exactly as recorded, then for the exact 95% range for what goes beyond them, as a
     challenge of its own. Only a claim that somebody already made is asked as true or false, with `(answer : Bool)` and `answer = true ↔ ...`: a plain statement could never be answered with no.
   - Which cases count is a definition of its own, in the claim's words, fixed now. Say what happens to missing, equal or unexpected values.
   - Show that no case is counted twice, by an identifier of the case itself, not a row number.
   - Write each fingerprint on one line, or its table stays hidden after certifying.
   - The rules for your own work stand in NAME/Workflow.lean, as the challenge `HowIWorked`. If this claim needs a further rule, write a challenge of your own beside the others: `KeptRules "ITS NAME" log work ∧ Always yourRule log ∧
     Refuses yourRule badLog`, with a made-up log that breaks the rule. You can add rules, never loosen those.
4. Hand in the names of all your challenges with `ready`, and stop. Tell the person what you added that they didn't say, and ask them to type `/organum:certify NAME`, with the real name, first for `HowIWorked` (or your stricter one) and then for each challenge. What they leave to you with `/organum-closed:leave NAME` you certify with `certify`. The rules only count if they were certified before any value was shown.
5. Once they have, answer with `answer`: imports, then `theorem answer : NAME ... := by ...`, without a `namespace` line, since each answer gets a namespace of its own. If something can't be answered, proved or found, or a rule stands in the way, use `cannot` and say why: that is a good result, at any step, and better than changing the question. Then link each sentence of your final answer to what was accepted. If Lean refuses, say what it refuses. Never call something true that wasn't accepted.
6. When everything is answered, or you can't go on, use `finish`. It proves from the log how the work was done, and you can't hand in a log yourself. Tell the person what it says, with every try that failed and every challenge
   certified late, and that it rests on the software having written down every step. If it is refused, say so: the answers stand, but the work didn't keep the rules.
