# Measured retrieval comparison

Both collections use E5 and cosine distance, Top K=3. Labels were defined from source inspection before querying. A relevant hit contains a directly useful fact, not merely the same topic. Coverage is presence of the explicit required evidence fragments; it is not an LLM judgment.

| Query | Baseline relevant / 3 | Chunk relevant / 3 | Baseline chars | Chunk chars | Required-fact coverage baseline / chunks |
|---|---:|---:|---:|---:|---:|
| What time do you close on Friday? | 1 | 1 | 4196 | 1111 | 1.00 / 1.00 |
| What fully plant based food can I order? | 2 | 2 | 4241 | 1893 | 1.00 / 1.00 |
| What is the price of the thick drinking chocolate? | 1 | 1 | 4316 | 1489 | 1.00 / 1.00 |
| Are pastries safe for a severe nut allergy? | 1 | 1 | 4241 | 1610 | 1.00 / 1.00 |
| Can I bring my dog and sit outdoors? | 1 | 1 | 4564 | 624 | 1.00 / 1.00 |

Mean precision@3 = 0.40 in both; mean required-fact coverage = 1.00 in both. Mean text falls from 4311.6 to 1345.4 characters, a 68.80% reduction. The comparison supports a context-size improvement, not a precision improvement.

Full retrieved text, exact distances, IDs, source/section metadata and individual labels are in documents.json and chunks.json. Relevant-item labels differ in granularity between whole documents and sections, so do not interpret this as a universal benchmark.

A whole-file result can cover many follow-up questions; a section result may miss distant context. Preserved safety context costs tokens and is repeated across some dietary results. These five manually selected questions and literal fact checks are too small for statistical claims.
