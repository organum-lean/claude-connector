---
name: whole
description: In a closed Organum project, formalize a whole text, every sentence of it, with the papers it rests on and what is lost if an assumption is false.
argument-hint: the text and what you want from it, in your own words
---
The person wants: $ARGUMENTS

You have only the tools of the server `door`, and each use is written down. Tables show their columns and number of rows, no values, until every question on your list is certified. The person certifies twice: first what the task means, then the questions.

FIRST STOP: WHAT THE TASK MEANS
1. `open` the text, which also saves it. If it is saved already, begin with `sentences` and its file name. `sentences` cuts it, so that nobody chooses which ones count. Leave out only menus and the list of references, with `first` and `last`.
2. With `draft`, write the first challenge in a module of its own. It says what it means to have done the task, never that the text is right. `Formalizes` stands in NAME/Task.lean; read that file first, since it ends with a made-up example.
   `def WholeText (tree : List Place) (assumptions : List Assumption) (whatIf : List (Doubt × List Ref)) : Prop := Formalizes (text.value.map fun r => ⟨r.source, r.n, r.words⟩) STEPS [NAMES] tree assumptions whatIf`
   Its only blanks are these three. A table that it speaks of stands in it as the record itself (`counts.value`), never as a further blank: any made-up table could fill that. What you want of a table that doesn't exist yet belongs in a question of its own, later.
   STEPS is how deep cited papers are followed. NAMES are the assumptions that must be among those listed. Use the person's words where they gave some. If the person asked for more than this, write it into the same challenge, joined with `∧` and nothing else, or no tree can be shown. Try the challenge on a small made-up tree of your own before you ask the person to certify it: a mistake there costs a second certification, which you can't give yourself.
3. Tell the person what you added that they didn't say. Ask them to type `/organum:certify` with its name, and with `HowIWorked`, the rules for your own work in NAME/Workflow.lean. Then stop.

SECOND STOP: THE QUESTIONS
4. Plan a place for each sentence. A place ends in one of six ways:
   - `tested`: it is a question about data, and answered. If the answer goes against the sentence, or a conclusion no longer follows, begin its `says` with `NO: `. The page then says that it fails, and what falls with it.
   - `derived`: it is a conclusion from other sentences (`needs`), often only with an assumption (`assumes`). Write what is concluded as an `Argument` and say what follows if the assumption is false. A sentence that says why something is so is nearly always one of these.
   - `follows`: it rests on a cited paper. `open` that paper, cut it with `sentences`, and give a place to each sentence that this one needs, one step deeper. If the paper can't be opened, the sentence is `printed`, and say so.
   - `printed`: a source says it, and nobody looked behind it. `cannot`: it claims something that can't be tested here, and why. `noClaim`: it says nothing about the world. A sentence that is hard to test isn't `noClaim`.
   Say why for each of the last three. Test what matters most to the text first, not what is easiest.
5. Find the data with `search`, `open` and `fetch`. Enter columns with `record`. A table that a paper prints goes in with `quote`, also from a cited paper that `open` saved: for each value, its whole row as the words. When that isn't enough, write programs: `sample` shows how a file is built, `program` tests one on cases that you worked out by hand (also empty, missing, equal and odd values), and `run` uses it on the real data and gives a record. A run has 25 minutes, so for much data fetch in several lists, run on each, and let another program put the results together. Do all of this now, since a question has to name its record. Before a long fetch, work out how much data the question needs to tell a true claim from a false one, and get that much.
6. For each question and each argument, use `method` before you write its Lean, and hold the Lean against the list that it gives back. Then `draft` it. A question is a `Question`, with its made-up right and wrong answers and two made-up tables as large as the real one: one in which the sentence is true, one in which it is false. Its challenge is `def NAME (answer : TYPE) : Prop := question.Answered answer`, and that of an argument is `def NAME : Prop := argument.Holds`. Say above each, in plain sentences, what it asks, what it assumes, and what it leaves out. Ask for the values themselves, and for the exact 95% range where the sentence goes beyond the recorded cases, not whether they pass a limit that you chose.
7. For a rule on your own work that this text needs beyond the given ones, write a challenge of your own: `KeptRules "ITS NAME" log work ∧ Always yourRule log ∧ Refuses yourRule badLog`. You can add rules, never loosen them.
8. `ready` with all their names, the most important first. Show the person each one: the sentence, its made-up answers in plain words, how wide the answer will be. They certify some with `/organum:certify NAME` and leave others to you with `/organum-closed:leave NAME`. Then stop.

THE ANSWERS
9. Certify with `certify` what they left to you, reading it again as a stranger would. Values open once every question on the list is certified.
10. `answer` each: imports, then `theorem answer : NAME ... := by ...`, without `namespace`. `unfold NAME Question.Answered Question.tried question; decide +kernel` proves most questions. For a long table, prove the parts one by one, and only those that need it with `decide +kernel`. The kept answer is `Answers.TryN.answer` in the module `NAME.Answers.TryN`.
11. The last answer is the tree, for the first challenge. Write the tree in this answer itself, not in a module of its own. `nth` picks a sentence by its number, so its words needn't be copied. In `whatIf` say for each assumption exactly which sentences lose their support, and do the same for tested sentences that others rest on and that could plausibly turn out false, for example because of an error in the data.
   `theorem answer : WholeText tree assumptions whatIf := by refine ⟨by decide +kernel, ?_⟩; unfold tree; repeat (first | exact trivial | refine ⟨trivial, ?_⟩ | refine ⟨Answers.TryN.answer, ?_⟩ | ...)`, with one `refine` for each answer.
12. `finish` proves from the log how the work was done.
13. Tell the person: how many sentences ended in each way; what you found, beside the text's own figure where it gives one; what each finding rests on; what is lost if each assumption is false; every try that failed, and what `finish` said. The page is tree.html. Losing support doesn't make a sentence false. Never call something true that wasn't accepted.

IF THE WORK IS DONE ALREADY, AND SOMETHING IT RESTS ON TURNS OUT WRONG
Begin with `read` tree.md, and carry the correction through. Don't do the rest again.
- An assumption or a sentence that is now known to be false: the tree says what is lost, and Lean checked that. No new answer is needed.
- A record that is wrong: enter the right data as a new record, then mark the old one with `wrong`. A question that names the old record can't be asked of the new one, so `draft` it again under a new name with the new record, use `method`, hand in the new ones with `ready`, and stop for the person. Then answer them, and the tree with them.
- Something that no sentence rests on: say so, and change nothing.
Then say for each sentence whether it stands, with the figures as they are now. A sentence whose question now has another answer may have lost its support even though Lean accepts the new answer.

If the same step is refused twice for the same reason, don't try it a third time: say what stands in the way, and what the person would have to type. If something can't be done, or a rule gets in the way, say so with `cannot` and go on with the rest. That is a good result, at any step, and better than changing a question.
