These come from the hybrid run in `results/hybrid.json`, the better of the two and
the one `app.py` uses. They are ranked by how badly they would hurt a real user.

**1. It gives confident wrong totals.** Asked which semester has the highest total
credits, it said Semester VI with 370 credits. The answer is Semester V with 24. The
370 is Semester VII's total of internal exam marks, so it read the wrong column of the
wrong table. It also said Semester I has 10 credits (it has 20) and Semester VI has 18
(it has 22.5). These are the most dangerous answers because they look finished.

*What I would fix next:* stop asking a language model to read totals out of a
flattened table. Parse the eight semester tables once, when the index is built, and
answer "how many credits" and "which is highest" from that data. The model would only
write the sentence.

**2. The right answer can carry the wrong page.** The Linear Algebra marks and the
Database prerequisite were both correct, but cited page 1 instead of pages 6 and 76.
The list of Semester V courses was correct but cited page 47 instead of 99. The likely
cause of the page 1 citations is my prompt: it numbers the passages [1] to [5], and
the model copies that number as if it were a page.

*What I changed in the app:* it now ignores the model's page number and picks the
retrieved page that best matches the answer. On these saved answers that gives the
expected page for 9 of the 10 correct ones (the model managed 6), and the tenth is a
page that also states the answer. *What I would fix next:* test this on new questions,
and remove the passage numbers from the prompt.

**3. It refuses questions it has the answer to, and small changes in wording matter.**
It replied NOT_FOUND to the NAAC grade, the Semester VI clock hours and the Project
Part-I marks, although the passage with the answer was in front of it each time. In a
separate check outside the 25 questions, removing "(SEE)" from the Operating Systems
exam question changed a correct "3 Hours" to "60 Marks long".

*What I would fix next:* add two or three rewordings of every test question, so the
score measures stability and not one lucky phrasing. Then try a prompt that makes the
model quote the supporting line first and answer second, and keep it only if the five
unanswerable questions are still refused.

**What the numbers do not show.** The 0% hallucination rate covers only the five
questions with no answer in the document. On the 20 answerable ones, the hybrid run
still gave four wrong answers. With 25 questions, one question moves accuracy by four
points, so treat these scores as a direction, not a precise measurement.
