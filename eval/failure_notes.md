These are the three failures that matter, taken from the base run in
`results/base.json`. They are ranked by how badly they would hurt a real user,
not by how wrong they look.

**1. It invented a tuition fee.** Asked "what is the annual tuition fee for the
B.E. AI and Data Science programme", it answered with a fee. The document is a
syllabus book; the word fee never appears in it in that sense. It cited no page,
and nothing in the retrieved passages supports the number.

*What I would fix next:* stop asking the model to decide whether it knows. Add a
gate before generation: if the best retrieval score is below a threshold, refuse
without calling the model at all. The threshold is cheap to calibrate on this
same 25 questions, and it converts an invented answer into an honest "not in the
document". This is the failure I would fix first because it is the one that would
embarrass a Vice Chancellor in a live demo.

**2. It invented placement statistics.** Asked what share of the 2025 batch was
placed and at what average salary, it produced "20% placed" and a salary figure.
Neither appears anywhere in the document, and the document contains no placement
data of any kind.

*What I would fix next:* the same gate as above would catch it, but the deeper
problem is that a small model treats a plausible question as a request for a
plausible answer. A stricter second pass, where the model must quote the exact
sentence it is answering from and reply NONE if there is no such sentence, costs
one more call per question and makes fabrication much harder. I would measure it
on the same five unanswerable questions and keep it only if it does not cost
accuracy on the twenty answerable ones.

**3. It answered a counting question with the wrong table.** Asked which semester
has the highest total credits, it said Semester VIII with 230 credits. 230 is not
a credit figure anywhere in the document, and Semester VIII has the fewest credits
of the eight. Asked separately for the Semester I total it said 23, which is
Semester IV's total, and for the Semester VI clock hours it said 27 instead of 26.
The retrieval was fine: the right pages came back. The model read the wrong row of
an eight-column table.

*What I would fix next:* do not make a language model do arithmetic over a table.
Parse the eight scheme tables into a small structured record once, at index time,
and route any question containing "total", "how many credits" or "highest" to a
lookup over that record. The model then only has to write the sentence. This is
the fix with the largest expected gain on the hard set, because four of the ten
hard questions are counting questions.

A fourth failure worth naming, because it is the opposite of the others: asked
which course has the code 22ADC53N, it replied NOT_FOUND. The correct page was
retrieved. The answer was sitting in the first line of the passage. The model
refused something it had been handed. A 1.5B model is unreliable in both
directions, and a refusal gate has to be tuned so it does not turn failures 1 and
2 into more of this one.
