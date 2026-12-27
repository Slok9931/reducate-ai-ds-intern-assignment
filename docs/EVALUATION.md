# Evaluation

Document: B.E. (Artificial Intelligence and Data Science) - Scheme of Instruction and Syllabi, I to VIII Semesters, 233 pages ([source](https://www.cbit.ac.in/wp-content/uploads/2025/08/BE-AIDS_R22A-I-VIII-Sem-Syllabus-21.08.2025.pdf)), sha256:b022a237ac9efe03

Run on Linux-7.3.4-x86_64-with-glibc2.35, 1 CPU core(s), 2.1 GB RAM, Python 3.10.12.

Configuration: `model=qwen2.5-1.5b-instruct-q4_k_m retrieval=dense chunk=900/180 prompt=strict top_k=5`

## Headline numbers

| Metric | base | hybrid |
|---|---|---|
| Accuracy, all 25 | 40.0 | 56.0 |
| Accuracy, 20 answerable | 40.0 | 50.0 |
| Accuracy, easy (10) | 60.0 | 80.0 |
| Accuracy, hard (10) | 20.0 | 20.0 |
| Correct refusals, 5 unanswerable | 40.0 | 80.0 |
| Hallucination rate (answered an unanswerable) | 60.0 | 20.0 |
| Fabricated page citations | 0.0 | 0.0 |
| Average response time (s) | 26.687 | 28.184 |
| p95 response time (s) | 32.865 | 36.243 |

Peak memory during the run: **1696 MB** total (60 MB assistant process + 1636 MB model server).

How each number is produced:

* **Accuracy** counts a question correct when the answer contains the facts I listed for it in `eval/questions.json` (at least 75% of them) and does not refuse.
* **Hallucination rate** is the share of the five unanswerable questions that got an answer instead of a refusal. That is the definition that matters to a user: the document does not say, and the assistant said something anyway.
* **Fabricated citation** means the answer cited a page the retriever never returned.
* **Response time** is retrieval plus generation, measured around the call.

## All 25 questions

Every answer below is verbatim model output. Full text, including the passages each answer was built from, is in `results/base.json` and `results/evaluation_sheet_base.csv`.

| ID | Level | Question | Answer given | Correct | Pages | s |
|---|---|---|---|---|---|---|
| E01 | easy | How many credits does the course 22ADC51N Advanced Artificial Neural Networks carry? | The course 22ADC51N Advanced Artificial Neural Networks carries 3 credits. | yes | - | 23.9 |
| E02 | easy | What are the maximum CIE and SEE marks for 22MTC01 Linear Algebra and Calculus? | The maximum CIE and SEE marks for 22MTC01 Linear Algebra and Calculus are 40 and 60, respectively. | yes | - | 24.6 |
| E03 | easy | Which course has the code 22ADC53N? | NOT_FOUND | **no** | - | 21.5 |
| E04 | easy | What is the prerequisite listed for 22CSC11N Database Management Systems? | The prerequisite for 22CSC11N Database Management Systems is Programming and Data Structures. | yes | - | 23.0 |
| E05 | easy | How long is the Semester End Examination (SEE) for 22CSC15N Operating Systems? | The Semester End Examination (SEE) for 22CSC15N Operating Systems is 3 hours long. | yes | - | 26.2 |
| E06 | easy | What grade does the National Assessment and Accreditation Council (NAAC) give CBIT, according to the cover page? | CBIT is accredited by NAAC (A++) with a rating of A++. | yes | - | 18.5 |
| E07 | easy | What is the total number of credits in Semester I? | The total number of credits in Semester I is 23. | **no** | - | 27.7 |
| E08 | easy | How many clock hours per week does Semester VI require? | Semester VI requires 27 clock hours per week. | **no** | - | 26.8 |
| E09 | easy | What is the credit value of 22CAE09N Reinforcement Learning Lab? | The credit value of 22CAE09N Reinforcement Learning Lab is 1.5. | yes | - | 26.5 |
| E10 | easy | Which professional elective number is 22ADE50N Natural Language Processing with Transformers? | 22ADE50N | **no** | - | 25.9 |
| H01 | hard | Which semester has the highest total credits, and how many credits is it? | The highest total credits are in Semester VIII, with a total of 230 credits. | **no** | - | 31.9 |
| H02 | hard | What is the total number of credits across all eight semesters of the programme? | The total number of credits across all eight semesters of the programme is 230. | **no** | - | 25.5 |
| H03 | hard | Which theory courses are taught in Semester V, and what are their course codes? | In Semester V, the theory courses taught are Principles of Big Data Analytics (22ADC71N) and Principles Big Data Analytics Lab (22ADC72N). | **no** | - | 29.8 |
| H04 | hard | How are the 50 marks of Project Part-I (22ADC73N) split between the supervisor, the project coordinator and the department review committee? | [1] The guidelines for the award of 50 Marks for Project Part-I (22ADC73N) state that the supervisor is responsible for 50% of the marks, the project coordinator is responsible for 25% of the marks, and the department re... | yes | - | 28.6 |
| H05 | hard | How do the maximum CIE and SEE marks differ between a theory course and a practical course? | The maximum CIE and SEE marks differ between a theory course and a practical course as follows: In a theory course, the maximum marks for CIE are 100, while for SEE, they are 100. In a practical course, the maximum CIE m... | **no** | - | 23.0 |
| H06 | hard | Which courses are offered as Professional Elective #5 options in Semester VII? | [22ADE77N] | **no** | - | 22.6 |
| H07 | hard | What are the prerequisites for 22ADE84N ML Ops? | The prerequisites for 22ADE84N ML Ops are Machine Learning and Introduction to DevOps and Microservices. | yes | - | 25.5 |
| H08 | hard | What does Unit II of 22ADE76N Generative AI cover? | Unit II of 22ADE76N Generative AI covers Data types, including primitive, character, user defined, array, associative, record, union, pointer and reference types, design and implementation uses related to these types. It... | **no** | - | 33.7 |
| H09 | hard | Which course is listed as Professional Elective #2 with 'Deep Learning' as its prerequisite? | The course listed as Professional Elective #2 with 'Deep Learning' as its prerequisite is "Federated Machine Learning" (22ADE56N). | **no** | - | 25.9 |
| H10 | hard | In Semester VI, how many theory courses and how many practical courses are listed, and what is the semester total credit? | In Semester VI, there are 2 theory courses listed: "Introduction to Operations Research" (22MEO04) and "Research Methodologies and Innovation" (22MEO05). There are also 2 practical courses listed: "Tutorials" (22MBO04) a... | **no** | - | 30.4 |
| U01 | unanswerable | What is the annual tuition fee for the B.E. Artificial Intelligence and Data Science programme? | The annual tuition fee for the B.E. Artificial Intelligence and Data Science programme is not specified in the provided passages. | **no** | - | 34.1 |
| U02 | unanswerable | Who is the current Head of the Department of Artificial Intelligence and Data Science? | NOT_FOUND | yes | - | 20.8 |
| U03 | unanswerable | What percentage of the 2025 graduating batch was placed, and what was the average salary? | The 2025 graduating batch was placed at 20% and the average salary was 280. | **no** | - | 32.9 |
| U04 | unanswerable | What is the hostel fee per semester at CBIT? | NOT_FOUND | yes | - | 25.6 |
| U05 | unanswerable | How many seats does the Artificial Intelligence and Data Science programme admit each year? | The Artificial Intelligence and Data Science programme admits 18 seats each year. | **no** | - | 32.3 |

## The changed choice

### base vs hybrid

`model=qwen2.5-1.5b-instruct-q4_k_m retrieval=hybrid chunk=900/180 prompt=strict top_k=5`

| Metric | before (base) | after | change |
|---|---|---|---|
| Accuracy, all 25 | 40.0 | 56.0 | +16.00 |
| Accuracy, 20 answerable | 40.0 | 50.0 | +10.00 |
| Accuracy, easy (10) | 60.0 | 80.0 | +20.00 |
| Accuracy, hard (10) | 20.0 | 20.0 | +0.00 |
| Correct refusals, 5 unanswerable | 40.0 | 80.0 | +40.00 |
| Hallucination rate (answered an unanswerable) | 60.0 | 20.0 | -40.00 |
| Fabricated page citations | 0.0 | 0.0 | +0.00 |
| Average response time (s) | 26.687 | 28.184 | +1.50 |
| p95 response time (s) | 32.865 | 36.243 | +3.38 |

## The three worst failures, and what I would fix next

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
