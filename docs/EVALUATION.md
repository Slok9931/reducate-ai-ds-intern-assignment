# Evaluation

Document: B.E. (Artificial Intelligence and Data Science) - Scheme of Instruction and Syllabi, I to VIII Semesters, 233 pages ([source](https://www.cbit.ac.in/wp-content/uploads/2025/08/BE-AIDS_R22A-I-VIII-Sem-Syllabus-21.08.2025.pdf)), sha256:b022a237ac9efe03

Run on macOS-27.3.1-arm64-arm-64bit-Mach-O, 8 CPU core(s), 8.6 GB RAM, Python 3.13.1.

Configuration: `model=qwen2.5:3b retrieval=dense chunk=900/180 prompt=strict top_k=5`

## Headline numbers

| Metric | base | hybrid |
|---|---|---|
| Accuracy, all 25 | 40.0 | 60.0 |
| Accuracy, 20 answerable | 25.0 | 50.0 |
| Accuracy, easy (10) | 30.0 | 70.0 |
| Accuracy, hard (10) | 20.0 | 30.0 |
| Correct refusals, 5 unanswerable | 100.0 | 100.0 |
| Hallucination rate (answered an unanswerable) | 0.0 | 0.0 |
| Wrong answer given, 20 answerable | 40.0 | 20.0 |
| Answers that cite a page | 100.0 | 100.0 |
| Fabricated page citations | 8.0 | 12.0 |
| Average response time (s) | 4.812 | 3.837 |
| p95 response time (s) | 5.845 | 4.841 |

Peak memory during the run: **2573 MB** total (66 MB assistant process + 2508 MB model server).

**Made something up, counting wrong answers too:** base 8 of 25, hybrid 4 of 25.

How each number is produced:

* **Accuracy** counts a question correct when the answer contains the facts I listed for it in `eval/questions.json` (at least 75% of them) and does not refuse.
* **Hallucination rate** is the share of the five unanswerable questions that got an answer instead of a refusal. That is the definition that matters to a user: the document does not say, and the assistant said something anyway.
* **Wrong answer given** is the share of the 20 answerable questions that got a confident but incorrect answer. The rest of the misses were refusals.
* **A refusal** is `NOT_FOUND` or a first sentence that says the document does not give the answer.
* **Fabricated citation** means the answer cited a page the retriever never returned.
* **Response time** is retrieval plus generation, measured around the call.

## All 25 questions: hybrid run

Every answer below is verbatim model output. Full text, including the passages each answer was built from, is in `results/hybrid.json` and `results/evaluation_sheet_hybrid.csv`.

| ID | Level | Question | Answer given | Correct | Pages | s |
|---|---|---|---|---|---|---|
| E01 | easy | How many credits does the course 22ADC51N Advanced Artificial Neural Networks carry? | 22ADC51N Advanced Artificial Neural Networks carries 3 credits [p. 100]. | yes | 100 | 3.5 |
| E02 | easy | What are the maximum CIE and SEE marks for 22MTC01 Linear Algebra and Calculus? | The maximum CIE marks for 22MTC01 Linear Algebra and Calculus is 40 [p. 1]. The maximum SEE marks is 60 [p. 1]. | yes | 1 | 4.2 |
| E03 | easy | Which course has the code 22ADC53N? | The course with the code 22ADC53N is Advanced Artificial Neural Networks Lab [p. 99]. | yes | 99 | 4.5 |
| E04 | easy | What is the prerequisite listed for 22CSC11N Database Management Systems? | The prerequisite for 22CSC11N Database Management Systems is Programming and Data Structures. [p. 1] | yes | 1 | 2.3 |
| E05 | easy | How long is the Semester End Examination (SEE) for 22CSC15N Operating Systems? | The Semester End Examination (SEE) for 22CSC15N Operating Systems is 3 Hours [p. 104]. | yes | 104 | 3.8 |
| E06 | easy | What grade does the National Assessment and Accreditation Council (NAAC) give CBIT, according to the cover page? | NOT_FOUND | **no** | - | 2.8 |
| E07 | easy | What is the total number of credits in Semester I? | The total number of credits in Semester I is 10 [p. 1]. | **no** | 1 | 4.9 |
| E08 | easy | How many clock hours per week does Semester VI require? | NOT_FOUND | **no** | - | 4.1 |
| E09 | easy | What is the credit value of 22CAE09N Reinforcement Learning Lab? | The credit value of 22CAE09N Reinforcement Learning Lab is 1.5 [p. 198]. | yes | 198 | 3.0 |
| E10 | easy | Which professional elective number is 22ADE50N Natural Language Processing with Transformers? | [1] (page 118) 22ADE50N Natural Language Processing with Transformers Professional Elective#2 | yes | 118 | 2.8 |
| H01 | hard | Which semester has the highest total credits, and how many credits is it? | The highest total credits are in SEMESTER-VI with 370 credits [p. 127]. | **no** | 127 | 4.1 |
| H02 | hard | What is the total number of credits across all eight semesters of the programme? | NOT_FOUND | **no** | - | 4.8 |
| H03 | hard | Which theory courses are taught in Semester V, and what are their course codes? | The theory courses taught in Semester V are: - 22ADC51N Advanced Artificial Neural Networks [p. 47] - 22ADC52N Introduction to Data Science [p. 47] - 22CSC15N Operating Systems [p. 47] - 22CSC21N Software Engineering [p.... | yes | 47 | 7.2 |
| H04 | hard | How are the 50 marks of Project Part-I (22ADC73N) split between the supervisor, the project coordinator and the department review committee? | NOT_FOUND | **no** | - | 3.3 |
| H05 | hard | How do the maximum CIE and SEE marks differ between a theory course and a practical course? | NOT_FOUND | **no** | - | 4.8 |
| H06 | hard | Which courses are offered as Professional Elective #5 options in Semester VII? | NOT_FOUND | **no** | - | 4.3 |
| H07 | hard | What are the prerequisites for 22ADE84N ML Ops? | The prerequisites for 22ADE84N ML Ops are: - Machine Learning. - Introduction to DevOps and Microservices. [p. 213] | yes | 213 | 3.8 |
| H08 | hard | What does Unit II of 22ADE76N Generative AI cover? | Unit II of 22ADE76N Generative AI covers Generative Adversarial network (GAN) including its introduction, various architectures such as Deep Convolution GAN, Wasserstein GAN with Gradient Penalty (WGAN-GP), Conditional G... | yes | 181 | 4.5 |
| H09 | hard | Which course is listed as Professional Elective #2 with 'Deep Learning' as its prerequisite? | The course listed as Professional Elective #2 with 'Deep Learning' as its prerequisite is FEDERATED MACHINE LEARNING [p. 110]. | **no** | 110 | 4.6 |
| H10 | hard | In Semester VI, how many theory courses and how many practical courses are listed, and what is the semester total credit? | In Semester VI, there are 6 theory courses and 3 practical courses listed. The semester total credit is 18 [p. 127]. | **no** | 127 | 4.5 |
| U01 | unanswerable | What is the annual tuition fee for the B.E. Artificial Intelligence and Data Science programme? | NOT_FOUND | yes | - | 2.1 |
| U02 | unanswerable | Who is the current Head of the Department of Artificial Intelligence and Data Science? | NOT_FOUND | yes | - | 1.9 |
| U03 | unanswerable | What percentage of the 2025 graduating batch was placed, and what was the average salary? | NOT_FOUND | yes | - | 2.9 |
| U04 | unanswerable | What is the hostel fee per semester at CBIT? | NOT_FOUND | yes | - | 4.1 |
| U05 | unanswerable | How many seats does the Artificial Intelligence and Data Science programme admit each year? | NOT_FOUND | yes | - | 3.2 |

## The changed choice

### base vs hybrid

`model=qwen2.5:3b retrieval=hybrid chunk=900/180 prompt=strict top_k=5`

| Metric | before (base) | after | change |
|---|---|---|---|
| Accuracy, all 25 | 40.0 | 60.0 | +20.00 |
| Accuracy, 20 answerable | 25.0 | 50.0 | +25.00 |
| Accuracy, easy (10) | 30.0 | 70.0 | +40.00 |
| Accuracy, hard (10) | 20.0 | 30.0 | +10.00 |
| Correct refusals, 5 unanswerable | 100.0 | 100.0 | +0.00 |
| Hallucination rate (answered an unanswerable) | 0.0 | 0.0 | +0.00 |
| Wrong answer given, 20 answerable | 40.0 | 20.0 | -20.00 |
| Answers that cite a page | 100.0 | 100.0 | +0.00 |
| Fabricated page citations | 8.0 | 12.0 | +4.00 |
| Average response time (s) | 4.812 | 3.837 | -0.98 |
| p95 response time (s) | 5.845 | 4.841 | -1.00 |

## The three worst failures, and what I would fix next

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
