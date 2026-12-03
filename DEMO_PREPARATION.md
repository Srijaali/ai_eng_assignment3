# Demo preparation — The Wandering Kettle

## Start with this explanation

This project answers questions about a fictional café from seven supplied text files. E5 turns documents and questions into vectors. Chroma finds related evidence. MCP exposes the retrieval functions through a standard protocol. Ollama chooses a tool, but Python validates and executes it. The one-shot client retrieves once; the iterative agent can inspect observations and decide to retrieve again. No model was trained or fine-tuned.

The assignment PDF is the primary requirement source: two pages, requirements 1–20, a 2–4 page report and a video explaining Parts A–D. The pasted brief adds stronger tests, evidence, safeguards and this guide. Both were inspected. No email, push or submission was performed.

## Verified project location and setup

Project root on this Mac: `/Users/syedarijaali/Documents/Codex/2026-12-02/files-pasted-by-the-user-assignment/outputs/wandering-kettle`.

```bash
cd '/Users/syedarijaali/Documents/Codex/2026-12-02/files-pasted-by-the-user-assignment/outputs/wandering-kettle'
source ../../work/env.sh
curl http://localhost:11434/api/tags
# If the native server is no longer running, in another terminal:
OLLAMA_MODELS="$TASK_ROOT/work/ollama-models" "$TASK_ROOT/work/ollama/ollama" serve
```

`work/` contains local bootstrap/model/cache files outside the clean submission archive. On a fresh Mac install native Ollama and uv, run `uv sync --locked --python python3.12`, pull the documented model(s), then build both indexes. README.md has exact setup. Python 3.12.4 is used because the shell default 3.10 is incompatible with the starter's >=3.11 requirement. uv.lock pins the installed library versions. The `.python-version` pin was changed from 3.14 to 3.12 to use the already installed interpreter.

## Architecture and information flow

```text
UTF-8 café files -> indexer -> passage-prefixed E5 vectors -> ChromaDB
                                     baseline: 7 whole-file records
                                     improved: 35 section records
Question -> Ollama + MCP-discovered tool definitions -> requested action
         -> Python schema/name validation -> MCP client tools/call
         -> server retrieval -> source text, metadata, distances
         -> role=tool observation -> updated message history -> Ollama
         -> another action OR proposed final -> quote verification -> output
```

MCP is the interface between client and server; it does not implement embeddings or similarity search. The LLM has no direct Chroma connection. Part A's evaluation script calls Chroma directly specifically to isolate retrieval measurement from the MCP and LLM layers.

## Relevant files and functions

| File (relative to the exact project root above) | Important functions | Purpose |
|---|---|---|
| `steps/01_chromadb.py` | `main`, `search` | Original standalone in-memory vector baseline |
| `src/server/config.py` | `CONFIG` | Source paths, Chroma path, E5 and default Ollama tag |
| `src/server/indexer.py` | `load_text_files`, `index_documents`, `main` | Original seven-file persistent baseline |
| `src/server/retrieval.py` | `section_chunks`, `index_chunks`, `open_collection`, `query_records` | Assignment section improvement and raw measured records |
| `tools/evaluate_retrieval.py` | `CASES`, `main` | Five fixed queries, manual labels, coverage, character count, semantic comparison, metric check |
| `steps/02_mcp_raw.py` | `send`, `receive`, `main` | Original hand-assembled JSON-RPC client |
| `steps/03_mcp_sdk.py` | `main` | Original SDK client |
| `src/server/main.py` | `search`, `list_documents`, `get_document`, `search_chunks`, `get_collection` | MCP tools, old baseline preserved plus one new tool |
| `tools/capture_protocol.py` | `main`, nested `send`/`receive` | Complete actual wire capture with timeouts |
| `steps/04_rag.py` | `main`, `to_ollama_format` | Original one-shot LLM-enabled RAG |
| `src/client/main.py` | `mcp_tools_to_ollama_format`, `call_llm`, `generate_answer` | Original client, preserved; converter reused |
| `src/client/assignment.py` | `main`, `make_llm`, `make_planner`, `make_grounding_check`, `make_evidence_selector`, `CHALLENGE`, `QUESTIONS` | Assignment terminal CLI and reproducible question suites |
| `src/client/agent.py` | `one_shot` | One tool decision/execution and one final-generation call |
| `src/client/agent.py` | `run_agent` | Explicit iterative decision/action/observation loop |
| `src/client/agent.py` | `validate_action`, `execute_action` | Discovered-schema validation and actual MCP invocation |
| `src/client/agent.py` | `remember_sources`, `observation_message`, `grounded_final`, `complete_section_ids` | Provenance, readable observations, extractive grounding |
| `tests/` | original 17 tests | Starter vector/indexer/client/MCP integration coverage |
| `tests_assignment/test_retrieval.py` | retrieval/chunk tests | Actual retrieval plus source and warning preservation |
| `tests_assignment/test_mcp_live.py` | `test_real_sdk_tools_and_validation` | Real stdio server execution and schema errors |
| `tests_assignment/test_agent.py` | controlled scenario tests | Mocked LLM/MCP failures and history/loop correctness |
| `tools/demo_failures.py` | `main` | Saved observable mock failure demonstrations |
| `tools/run_checks.py` | `main` | Isolates original destructive DB fixture in a temporary directory |
| `COMPLIANCE_MATRIX.md` | requirement rows 1–20 | Rubric, implementation, evidence and remaining issues |

## Every meaningful change from the starter

1. Preserve all four step scripts, original client/indexer/config/tests and all seven café documents. Preserve the old README as README_STARTER.md and add assignment documentation.
2. Add a separate section index, using actual uppercase source headings. This avoids arbitrary cuts through item descriptions. Source file, section and line ranges survive retrieval. Shared kitchen warnings are copied into food/dietary context with allergens.txt attribution.
3. Add search_chunks to the existing MCP server. Its actual schema contains query length and Top K bounds. Original search/list/get tools remain available.
4. Add a measured evaluation script instead of claiming that chunking necessarily improves accuracy. Keep whole-file and chunk runs independently reproducible through their own indexing commands.
5. Add interactive/batch one-shot mode and a separate explicit ReAct function. Both use the same actual MCP tools and local Ollama integration.
6. Add name/JSON Schema validation, extra-argument rejection, default normalization, bounds, duplicate tracking, MCP error/empty/timeout handling, LLM error handling, maximum steps, final checks and consecutive-error stopping.
7. Keep every assistant tool-call message and append an Ollama tool response for every call. Execute one selected action per iteration; others receive deferred observations. Reject a final while deferred model requests remain uninvestigated. This addresses an observed premature-stop failure, not a hardcoded challenge sequence.
8. Add extractive source quotation checks: a model-selected quote must appear in successfully returned source context. Render confirmed quotations separately from unresolved information. This reduces fluent paraphrasing and does not independently prove relevance or complete coverage.
9. Separate decision prompts from final-generation instructions in one-shot mode. Use provider JSON Schema constraints for final one-shot generation and enable reasoning during generation after testing actual smaller-model failures. No private thinking is logged.
10. Declare jsonschema directly; update the lockfile without changing the starter's locked model libraries. Change the interpreter pin to 3.12 for the installed compatible Python. Native inference preserves MCP stdio and database architecture while enabling Metal.
11. Save failed as well as successful experiments, add automated tests and prepare the report, evidence index and compliance matrix. A larger local qwen3 model was evaluated only after repeated recorded 1.7b failures. The default source configuration remains available for baseline comparisons.

## Part A — run, explain and assess

```bash
uv run python steps/01_chromadb.py
uv run python -m server.indexer
uv run python -m server.retrieval
uv run python tools/evaluate_retrieval.py
```

Explain index_documents in order: glob .txt files → read UTF-8 → open persistent Chroma → create baseline collection → add IDs/text/metadata. Chroma invokes the E5 embedding function during add/query. Texts have passage: prefixes and queries query: prefixes because E5 was trained for that convention. The same multilingual model puts paraphrases/cross-language expressions into a comparable vector space.

The original step stored seven vectors of 384 dimensions. Actual oat-milk query distance: 0.194215059; manually calculated cosine: 0.194215330; squared L2: 0.388430670. Installed SentenceTransformerEmbeddingFunction.default_space() selects cosine. Do not repeat the generic Chroma L2 default as the actual metric. Norms were approximately 1; squared L2 is therefore about twice the cosine distance here. Distance is not confidence that a fact exists.

Top K means return the K nearest records. K=3 gives more context than K=1 but can include irrelevant evidence. Even an unrelated query has nearest neighbors. A missing-information test is essential.

Actual comparison: mean labelled precision@3 0.40 for both; mean required-fact coverage 1.00 for both; mean characters 4311.6 → 1345.4, a 68.8% reduction. The improvement is smaller context, with no demonstrated precision gain. The baseline can cover adjacent topics in a full file; sections can lose distant context. Safety-context copying costs some tokens. Five hand-labelled questions are a small experiment, not a general benchmark.

Full exact queries/hits/distances/text/relevance: evidence/part_a/documents.json and chunks.json. Read retrieval_comparison.md for the compact per-query table. The Japanese dog query has zero exact full-query substring hits but semantically retrieves faq.txt. This measures exact string matching, not BM25 or translated keywords. The original warm/freezing query also retrieved menu_drinks.txt despite its distinctive words being absent.

## Part B — actual MCP sequence and tools

```bash
uv run python steps/02_mcp_raw.py
uv run python steps/03_mcp_sdk.py
uv run python tools/capture_protocol.py
```

The raw client sends initialize with protocol 2025-06-18, empty client capabilities and a client identity; the server replies with the matching ID, protocol and server capabilities. Then notifications/initialized (no ID, no response) declares readiness. tools/list discovers definitions. tools/call invokes a name/argument object. The SDK handles the same exchange automatically and negotiated 2025-11-25 in this run.

Transport: server subprocess stdin/stdout, one newline-delimited JSON-RPC object per message. stdout must stay clean; server diagnostics go to stderr. MCP is not an HTTP server in this project.

All four tools:

- search(query required, top_k default 5): whole-file E5/Chroma search, formatted source/distances.
- list_documents(): get baseline IDs.
- get_document(name required): fetch an exact baseline ID, strip passage prefix; an absent name returns an explicit not-found message.
- search_chunks(query required/nonempty, top_k default 3/range 1–7): section search with actual metadata/distances and retained allergy context.

Read evidence/part_b/tools.json for complete actual descriptions and schemas. The following compact exchange is copied from the real wire capture (no request or response fields are reconstructed):

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "tools/call",
  "params": {
    "name": "list_documents",
    "arguments": {}
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "text": "allergens.txt\nfaq.txt\nhours_access.txt\nmenu_drinks.txt\nmenu_food.txt\nstaff_handbook.txt\nstory.txt",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "allergens.txt\nfaq.txt\nhours_access.txt\nmenu_drinks.txt\nmenu_food.txt\nstaff_handbook.txt\nstory.txt"
    }
  }
}
```

Trace it aloud: client writes tools/call → MCP dispatches list_documents → Python collection.get obtains IDs → MCP serializes result → client reads same ID and text block. For search, embedding_function and collection.query implement the underlying work; MCP standardizes how the function is discovered/called. tools/list itself does not perform retrieval.

## Part C — interactive one-shot and actual answers

```bash
OLLAMA_MODEL=qwen3:1.7b uv run python steps/04_rag.py
uv run python -m client.assignment --mode one-shot
uv run python -m client.assignment --mode one-shot --suite --output evidence/part_c/reproduced.json
```

The starter successfully chose search for a dog question, received 7401 characters, and answered with the actual terrace/inside/assistance-animal distinctions. The new CLI accepts different terminal questions. One-shot has one retrieval, answer generation and a relevance/abstention check, with no action loop: user → LLM tool decision → validated MCP invocation → retrieved context → LLM generation → grounding gate → displayed answer.

The following are actual evaluated results, not ideal expected answers. Repeating a local model can give a different tool choice or answer even with a fixed seed/version. A status of final means source quotations passed the gate; inspect relevance/completeness separately.

Model selection/assessment: Five topical questions returned source-supported answers; the absent EV-charger question abstained after the relevance check. Earlier model and checker failures remain in the evidence.

### What time do you close on Friday?

Tool decision: `[{"function": {"name": "search", "arguments": {"query": "closing time Friday"}}}]`

Status: `final`

Actual displayed answer:

```text
- [hours_access.txt] Friday: 8:00 to 22:00
```

### What fully plant based food can I order?

Tool decision: `[{"function": {"name": "search_chunks", "arguments": {"query": "fully plant based food", "top_k": 3}}}]`

Status: `final`

Actual displayed answer:

```text
- [allergens.txt] The roasted vegetable and hummus sandwich, the mushroom toast if we leave off the butter, the rice porridge, and the yuzu soda. Most days the soup is as well, but not always.
```

### What is the price of the thick drinking chocolate?

Tool decision: `[{"function": {"name": "search_chunks", "arguments": {"query": "price of thick drinking chocolate", "top_k": 3}}}]`

Status: `final`

Actual displayed answer:

```text
- [menu_drinks.txt] Thick drinking chocolate - $4.80
```

### Are pastries safe for a severe nut allergy?

Tool decision: `[{"function": {"name": "search_chunks", "arguments": {"query": "pastries and nut allergy", "top_k": 3}}}]`

Status: `final`

Actual displayed answer:

```text
- [allergens.txt] Almond croissants are made with almond paste and are handled on the same surface as the other pastries. If a nut allergy is severe, we cannot promise that any item from the pastry case is free of traces.
- [allergens.txt] We do not use peanuts anywhere in the kitchen.
- [allergens.txt] One preparation surface, one oven, one small sink. Everything is handled near everything else, so we cannot describe any item as free from traces of the things listed above.
```

### Can I bring my dog and sit outdoors?

Tool decision: `[{"function": {"name": "search", "arguments": {"query": "can I bring my dog and sit outdoors", "top_k": 5}}}]`

Status: `final`

Actual displayed answer:

```text
- [faq.txt] Dogs are welcome on the small terrace at the top of the stairs, but not inside the room itself. There is a water bowl by the terrace door. Assistance animals are welcome anywhere.
```

### Does the café have an electric vehicle charging station?

Tool decision: `[{"function": {"name": "search", "arguments": {"query": "electric vehicle charging station"}}}]`

Status: `insufficient_evidence`

Actual displayed answer:

```text
No confirmed answer to this question was found in the retrieved café information. Please ask the café directly.
```

Full retrieved contexts and proposed finals are in the selected evidence JSON, identified by evidence/final_runs.json. Earlier failed prompt attempts are retained separately rather than overwritten or treated as passes.

### Missing-information comparison

The seven source files were read and searched for electric/charging/EV information; they contain parking/transit details but no charging-station policy. The unguarded one-shot run stated that the café does not have an EV charging station and simultaneously called the information unavailable. That negative claim was unsupported. A nearest parking result cannot establish the absence of a charging facility.

The guarded mode checks exact source quotations and rejects unsupported output. Its unavailable-topic list remains model-generated; this is an observed limitation rather than a guarantee of perfect abstention. Read evidence/part_c/missing_before.json alongside the guarded run and manual assessment. If a safe stop appears, explain that it avoided displaying the proposed unsupported claim but did not answer the question substantively.

## Part D — show the explicit loop

```bash
# Use the exact evaluated model below for reproducing the selected demonstration:
export OLLAMA_MODEL='qwen3:4b-instruct-2507-q4_K_M'
export RAG_DECISION_THINK=false
uv run python -m client.assignment --mode react --challenge --output evidence/part_d/reproduced_challenge.json
uv run python -m client.assignment --mode react
```

Open src/client/agent.py:run_agent and point to these stages:

1. The same local LLM first extracts an observable information-needs checklist using a constrained JSON response and think=False. It lists tasks, not private reasoning or answers. Planning is recorded separately and is not counted as a tool-decision iteration. Initialize messages with the system instruction, exact question and checklist. Discover MCP schemas and convert definitions to Ollama format. Initialize seen calls, source evidence, deferred actions and trace.
2. Each bounded loop iteration calls ask_llm(messages, definitions). The LLM selects a tool or proposes a final; Python does not generate a hardcoded topic route.
3. For an action, validate_action checks the actual discovered schema. Additional execution policy rejects extra properties, blank queries and unsafe Top K values. Defaults are canonicalized before duplicate tracking.
4. execute_action calls session.call_tool across MCP with a timeout. It returns successful content or an error observation. A tool error is never treated as evidence.
5. remember_sources binds returned text to actual provenance. A source warning copied into a food chunk is attributed to allergens.txt separately.
6. Append the assistant message and a role=tool response with tool_name for every requested call. This is the installed Ollama provider format; there is no tool_call_id field in its message schema.
7. Execute at most the first requested action. Mark additional requests deferred, preserving their message slots. Subsequent model decisions must reselect these requests before a final can be accepted. The application does not automatically run a predetermined question-specific sequence.
8. A final must match the simple evidence/unavailable JSON schema and quote successful returned sources. Permission subjects are handled separately: another subject’s policy cannot establish permission, so absent explicit subject mentions produce a conservative unknown. A separate local LLM relevance check evaluates each remaining factual need, using the actual returned context. An over-strict quote-index map was tested and removed after genuine formatting failures; it is not part of the final implementation. The final fallback instead selects existing paragraph IDs and renders their original text. No-evidence finals and outstanding deferred requests are rejected with a repair observation. The LLM gets another decision within the same bound.
9. After a checker veto, the application requires a new observation and complete inspection of the currently cited sources. The LLM chooses those MCP calls. If free-form quotations remain unreliable, a final local LLM call selects existing paragraph IDs. Python validates the whitelist, expands complete sections, retains the actual kitchen warning and renders source text. This selection call is recorded separately and is not counted as another ReAct tool-decision iteration. Invalid IDs fall back to full real source texts. Stop on accepted/extractive final, three consecutive errors, LLM failure or the maximum iteration count. Safe stops explicitly say that enough verified evidence could not be obtained.

### Complete actual challenge trace

Exact question:

> I'm planning to visit the café with my cat. Can I sit outside, what food options are available, and are there any allergy considerations I should know about?

Observable checklist (not counted as agent tool-decision iterations): `["Can I sit outside?", "What food options are available?", "Are there any allergy considerations I should know about?", "Permission for cat"]`

Model: `qwen3:4b-instruct-2507-q4_K_M`; actual iterations: **9**; stopping condition: `selected_source_fallback`; elapsed 39.806 seconds.

Nine real decisions. A proposed quotation joined noncontiguous menu passages and was rejected. The paragraph-ID fallback rendered original whole source sections: terrace context, food options, allergy conditions and the shared-kitchen warning. Cat permission remains unconfirmed; no seating guarantee is invented.

#### Iteration 1

Observable decision: `tool`.

Selected tool: `list_documents`; actual arguments: `{}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
allergens.txt
faq.txt
hours_access.txt
menu_drinks.txt
menu_food.txt
staff_handbook.txt
story.txt
```

Subsequent observable decision: iteration 2 selected tool.

#### Iteration 2

Observable decision: `tool`.

Selected tool: `search_chunks`; actual arguments: `{"query": "can I sit outside", "top_k": 1}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
ID: faq.txt:4; distance: 0.17264699935913086
Metadata: {"safety_source": "", "source": "faq.txt", "section": "CAN I STAY AND WORK?", "line_end": 10, "line_start": 4}
passage: 

CAN I STAY AND WORK?

Yes, on most days. We ask for one order every ninety minutes, and we ask you
to move to a smaller table if the room fills up. On Friday and Saturday after
six in the evening we put the laptops away and the room becomes a place for
conversation instead.
```

Subsequent observable decision: iteration 3 selected tool.

#### Iteration 3

Observable decision: `tool`.

Selected tool: `search_chunks`; actual arguments: `{"query": "food options available", "top_k": 1}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
ID: menu_food.txt:14; distance: 0.16319602727890015
Metadata: {"section": "SANDWICHES", "line_start": 14, "source": "menu_food.txt", "line_end": 24, "safety_source": "allergens.txt"}
passage: The Wandering Kettle - Food Menu

SANDWICHES

Ham and comte on baguette - $5.80
Roasted vegetable and hummus - $5.60
Egg salad on milk bread - $4.90
Tuna and cucumber - $5.40

Sandwiches are made to order and take about eight minutes. If you are in a
hurry, tell the person at the register and they will suggest something from
the pastry case instead.

[Shared safety context from allergens.txt]
A NOTE ON THE KITCHEN

One preparation surface, one oven, one small sink. Everything is handled near
everything else, so we cannot describe any item as free from traces of the
things listed above.
```

Subsequent observable decision: iteration 4 selected tool.

#### Iteration 4

Observable decision: `tool`.

Selected tool: `search_chunks`; actual arguments: `{"query": "allergy considerations", "top_k": 1}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
ID: allergens.txt:3; distance: 0.15543705224990845
Metadata: {"section": "PLEASE TELL US", "safety_source": "allergens.txt", "source": "allergens.txt", "line_start": 3, "line_end": 7}
passage: The Wandering Kettle - Ingredients and Dietary Notes

PLEASE TELL US

Tell the person at the register before you order. The kitchen is small and we
would rather adjust a dish than apologise for one.

[Shared safety context from allergens.txt]
A NOTE ON THE KITCHEN

One preparation surface, one oven, one small sink. Everything is handled near
everything else, so we cannot describe any item as free from traces of the
things listed above.
```

Subsequent observable decision: iteration 5 selected final.

#### Iteration 5

Observable decision: `final`.

Proposed final:

```json
{"evidence":[{"source":"faq.txt","quote":"CAN I STAY AND WORK? Yes, on most days. We ask for one order every ninety minutes, and we ask you to move to a smaller table if the room fills up. On Friday and Saturday after six in the evening we put the laptops away and the room becomes a place for conversation instead."},{"source":"menu_food.txt","quote":"The Wandering Kettle - Food Menu SANDWICHES Ham and comte on baguette - $5.80 Roasted vegetable and hummus - $5.60 Egg salad on milk bread - $4.90 Tuna and cucumber - $5.40 Sandwiches are made to order and take about eight minutes. If you are in a hurry, tell the person at the register and they will suggest something from the pastry case instead."},{"source":"allergens.txt","quote":"The Wandering Kettle - Ingredients and Dietary Notes PLEASE TELL US Tell the person at the register before you order. The kitchen is small and we would rather adjust a dish than apologise for one."},{"source":"allergens.txt","quote":"One preparation surface, one oven, one small sink. Everything is handled near everything else, so we cannot describe any item as free from traces of the things listed above."}],"unavailable":["Permission for cat"]}
```

Application response: Can I sit outside?: The reference does not address whether sitting outside is possible or available.; What food options are available?: The answer lists food options from the menu but does not explicitly state that these are the only available food options or whether there are additional items beyond sandwiches and pastries. The reference confirms the sandwich items and a '; Are there any allergy considerations I should know about?: The reference does not specify any particular allergens or ingredients that may trigger allergies, nor does it list specific foods that might contain allergens. While it states that customers should inform the register before ordering and a Before finalizing, obtain a new observation and inspect complete source documents: allergens.txt, faq.txt, menu_food.txt

Subsequent observable decision: iteration 6 selected tool.

#### Iteration 6

Observable decision: `tool`.

Selected tool: `get_document`; actual arguments: `{"name": "faq.txt"}`.

Observation (successful MCP execution; JSON formatted for readability):

```text

The Wandering Kettle - Questions We Get Asked

CAN I STAY AND WORK?

Yes, on most days. We ask for one order every ninety minutes, and we ask you
to move to a smaller table if the room fills up. On Friday and Saturday after
six in the evening we put the laptops away and the room becomes a place for
conversation instead.

IS THERE WIRELESS INTERNET?

Yes. The network is called kettle-guest and the password is printed on the
back of the paper coaster under your cup. It changes every month.

POWER OUTLETS

There are six sockets along the window bench and two more beside the shelf of
secondhand books. The four small tables in the middle of the room have none,
which is deliberate.

DO YOU TAKE RESERVATIONS?

Not for one or two people. For groups of five or more, send a message the day
before and we will hold the long table by the window.

PAYMENT

Cash, all the usual contactless cards, and the two common QR payment apps.
We do not accept cheques or foreign currency. There is no minimum spend for
card payment and we do not add a service charge.

ANIMALS

Dogs are welcome on the small terrace at the top of the stairs, but not
inside the room itself. There is a water bowl by the terrace door. Assistance
animals are welcome anywhere.

CHILDREN

Very welcome. We have two high chairs and a box of wooden blocks under the
book shelf. We do not have a changing table.

TAKEAWAY

Everything on the drink menu can go in a paper cup. Bring your own container
and we take 50 cents off. We stopped offering plastic lids in 2023.

LOST PROPERTY

Anything left behind is kept in a crate behind the counter for one month.
Umbrellas, mostly.

```

Subsequent observable decision: iteration 7 selected tool.

#### Iteration 7

Observable decision: `tool`.

Selected tool: `get_document`; actual arguments: `{"name": "menu_food.txt"}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
The Wandering Kettle - Food Menu

ALL DAY PLATES

Soft scrambled eggs on sourdough - $6.20
Mushroom toast with thyme - $6.60
Soup of the day with bread - $5.40
Rice porridge with pickled plum - $5.00

The soup changes daily and is written on the small slate by the register. On
Mondays it is almost always root vegetable. The kitchen stops taking plate
orders thirty minutes before closing, so arrive earlier if you are hungry.

SANDWICHES

Ham and comte on baguette - $5.80
Roasted vegetable and hummus - $5.60
Egg salad on milk bread - $4.90
Tuna and cucumber - $5.40

Sandwiches are made to order and take about eight minutes. If you are in a
hurry, tell the person at the register and they will suggest something from
the pastry case instead.

PASTRY CASE

Croissant - $2.50
Almond croissant - $3.20
Cinnamon roll - $3.10
Lemon poppy seed cake - $2.90
Banana bread - $2.80

Pastries are delivered at seven in the morning from a bakery two streets away.
Whatever is left after four in the afternoon is sold at half price. Almond
croissants usually disappear before noon on weekends.

The banana bread is the only item we bake ourselves, using fruit that has gone
too soft to serve any other way.

```

Subsequent observable decision: iteration 8 selected tool.

#### Iteration 8

Observable decision: `tool`.

Selected tool: `get_document`; actual arguments: `{"name": "allergens.txt"}`.

Observation (successful MCP execution; JSON formatted for readability):

```text
The Wandering Kettle - Ingredients and Dietary Notes

PLEASE TELL US

Tell the person at the register before you order. The kitchen is small and we
would rather adjust a dish than apologise for one.

WITHOUT MILK

Oat milk and soy milk are both available at no extra charge, and every
espresso drink can be made with either. The thick drinking chocolate is made
with dairy and cannot be changed, because the recipe depends on it.

The banana bread and the lemon poppy seed cake both contain butter. The
roasted vegetable sandwich and the rice porridge contain no dairy at all.

WITHOUT WHEAT

We have no gluten free bread. The rice porridge and the soup of the day are
usually safe, but the soup sometimes uses a stock that contains barley, so ask
on the day. Pastries all contain wheat.

NUTS

Almond croissants are made with almond paste and are handled on the same
surface as the other pastries. If a nut allergy is severe, we cannot promise
that any item from the pastry case is free of traces.

We do not use peanuts anywhere in the kitchen.

WITHOUT ANIMAL PRODUCTS

Fully plant based at the moment: the roasted vegetable and hummus sandwich,
the mushroom toast if we leave off the butter, the rice porridge, and the
yuzu soda. Most days the soup is as well, but not always.

EGGS

Egg salad and the scrambled eggs are the obvious ones. The croissant and the
cinnamon roll are brushed with egg wash before baking.

A NOTE ON THE KITCHEN

One preparation surface, one oven, one small sink. Everything is handled near
everything else, so we cannot describe any item as free from traces of the
things listed above.

```

Subsequent observable decision: iteration 9 selected final.

#### Iteration 9

Observable decision: `final`.

Proposed final:

```json
{"evidence":[{"source":"faq.txt","quote":"CAN I STAY AND WORK? Yes, on most days. We ask for one order every ninety minutes, and we ask you to move to a smaller table if the room fills up. On Friday and Saturday after six in the evening we put the laptops away and the room becomes a place for conversation instead."},{"source":"menu_food.txt","quote":"ALL DAY PLATES Soft scrambled eggs on sourdough - $6.20 Mushroom toast with thyme - $6.60 Soup of the day with bread - $5.40 Rice porridge with pickled plum - $5.00 SANDWICHES Ham and comte on baguette - $5.80 Roasted vegetable and hummus - $5.60 Egg salad on milk bread - $4.90 Tuna and cucumber - $5.40 PASTRY CASE Croissant - $2.50 Almond croissant - $3.20 Cinnamon roll - $3.10 Lemon poppy seed cake - $2.90 Banana bread - $2.80"},{"source":"allergens.txt","quote":"WITHOUT MILK Oat milk and soy milk are both available at no extra charge, and every espresso drink can be made with either. The thick drinking chocolate is made with dairy and cannot be changed, because the recipe depends on it. The banana bread and the lemon poppy seed cake both contain butter. The roasted vegetable sandwich and the rice porridge contain no dairy at all."},{"source":"allergens.txt","quote":"WITHOUT WHEAT We have no gluten free bread. The rice porridge and the soup of the day are usually safe, but the soup sometimes uses a stock that contains barley, so ask on the day. Pastries all contain wheat."},{"source":"allergens.txt","quote":"NUTS Almond croissants are made with almond paste and are handled on the same surface as the other pastries. If a nut allergy is severe, we cannot promise that any item from the pastry case is free of traces."},{"source":"allergens.txt","quote":"WITHOUT ANIMAL PRODUCTS Fully plant based at the moment: the roasted vegetable and hummus sandwich, the mushroom toast if we leave off the butter, the rice porridge, and the yuzu soda. Most days the soup is as well, but not always."},{"source":"allergens.txt","quote":"EGGS Egg salad and the scrambled eggs are the obvious ones. The croissant and the cinnamon roll are brushed with egg wash before baking."}],"unavailable":["Permission for cat"]}
```

Application response: Unverified quotation or source: menu_food.txt

Stopping condition: `selected_source_fallback`.

Postprocessing (not an additional ReAct iteration): the constrained selector chooses only existing paragraph IDs. Whole-section expansion preserves conditions and kitchen warnings. Selected and expanded IDs are recorded below.

```json
{
  "evidence_selection": [
    "faq.txt:p12",
    "menu_food.txt:p2",
    "allergens.txt:p3",
    "allergens.txt:p4",
    "allergens.txt:p5",
    "allergens.txt:p7",
    "allergens.txt:p8",
    "allergens.txt:p12",
    "allergens.txt:p14"
  ],
  "expanded_evidence_ids": [
    "faq.txt:p11",
    "faq.txt:p12",
    "menu_food.txt:p1",
    "menu_food.txt:p2",
    "menu_food.txt:p3",
    "allergens.txt:p3",
    "allergens.txt:p4",
    "allergens.txt:p5",
    "allergens.txt:p6",
    "allergens.txt:p7",
    "allergens.txt:p8",
    "allergens.txt:p9",
    "allergens.txt:p10",
    "allergens.txt:p11",
    "allergens.txt:p12",
    "allergens.txt:p13",
    "allergens.txt:p14",
    "allergens.txt:p15",
    "allergens.txt:p16"
  ]
}
```

Final displayed answer:

```text
Verified source material:

[faq.txt:p11]
ANIMALS

[faq.txt:p12]
Dogs are welcome on the small terrace at the top of the stairs, but not
inside the room itself. There is a water bowl by the terrace door. Assistance
animals are welcome anywhere.

[menu_food.txt:p1]
ALL DAY PLATES

[menu_food.txt:p2]
Soft scrambled eggs on sourdough - $6.20
Mushroom toast with thyme - $6.60
Soup of the day with bread - $5.40
Rice porridge with pickled plum - $5.00

[menu_food.txt:p3]
The soup changes daily and is written on the small slate by the register. On
Mondays it is almost always root vegetable. The kitchen stops taking plate
orders thirty minutes before closing, so arrive earlier if you are hungry.

[allergens.txt:p3]
WITHOUT MILK

[allergens.txt:p4]
Oat milk and soy milk are both available at no extra charge, and every
espresso drink can be made with either. The thick drinking chocolate is made
with dairy and cannot be changed, because the recipe depends on it.

[allergens.txt:p5]
The banana bread and the lemon poppy seed cake both contain butter. The
roasted vegetable sandwich and the rice porridge contain no dairy at all.

[allergens.txt:p6]
WITHOUT WHEAT

[allergens.txt:p7]
We have no gluten free bread. The rice porridge and the soup of the day are
usually safe, but the soup sometimes uses a stock that contains barley, so ask
on the day. Pastries all contain wheat.

[allergens.txt:p8]
NUTS

[allergens.txt:p9]
Almond croissants are made with almond paste and are handled on the same
surface as the other pastries. If a nut allergy is severe, we cannot promise
that any item from the pastry case is free of traces.

[allergens.txt:p10]
We do not use peanuts anywhere in the kitchen.

[allergens.txt:p11]
WITHOUT ANIMAL PRODUCTS

[allergens.txt:p12]
Fully plant based at the moment: the roasted vegetable and hummus sandwich,
the mushroom toast if we leave off the butter, the rice porridge, and the
yuzu soda. Most days the soup is as well, but not always.

[allergens.txt:p13]
EGGS

[allergens.txt:p14]
Egg salad and the scrambled eggs are the obvious ones. The croissant and the
cinnamon roll are brushed with egg wash before baking.

[allergens.txt:p15]
A NOTE ON THE KITCHEN

[allergens.txt:p16]
One preparation surface, one oven, one small sink. Everything is handled near
everything else, so we cannot describe any item as free from traces of the
things listed above.

No confirmed information was retrieved for: Permission for cat
```

No private model reasoning is shown or invented. The exact runtime template only advertises thinking=true; the hybrid-model soft-switch and template experiments did not make this Thinking-only fine-tune suitable. The explicitly selected Instruct variant is recorded in the model field; the application uses documented sampling and records every output-limit retry. Output-limit telemetry is public metadata, not reasoning. The trace above is decisions, arguments, actual observations and application responses. Read the cat-related outcome carefully: a policy about dogs cannot establish permission for cats. An unavailable cat policy is different from a cat ban.

### Other genuine demonstrations

- simple: `evidence/part_d/delivery_simple.json` — actual model `qwen3:4b-instruct-2507-q4_K_M`, 2 decisions, stop `final`.
- compound: `evidence/part_d/delivery_compound.json` — actual model `qwen3:4b-instruct-2507-q4_K_M`, 6 decisions, stop `final`.
- missing: `evidence/part_d/delivery_missing.json` — actual model `qwen3:4b-instruct-2507-q4_K_M`, 6 decisions, stop `selected_source_fallback`.
- max_steps: `evidence/part_d/delivery_max.json` — actual model `qwen3:4b-instruct-2507-q4_K_M`, 1 decisions, stop `max_steps`.

```bash
uv run python -m client.assignment --mode react --question 'What time do you close on Friday?'
uv run python -m client.assignment --mode react --question 'Give me Friday closing time and the fully plant based options.'
uv run python -m client.assignment --mode react --question 'Does the café have an electric vehicle charging station?'
uv run python -m client.assignment --mode react --challenge --max-steps 1
uv run python tools/demo_failures.py
uv run python -m pytest tests_assignment/test_agent.py -v
```

The failure demo explicitly uses controlled mocked LLM/MCP responses; it is not a live model-success trace. It records unknown names, malformed/missing/wrong-type arguments, thrown MCP errors, empty responses, duplicates, LLM failure, premature-final repair and maximum-iteration stopping. The live MCP test separately checks actual schema enforcement and server transport.

## Actual tests, errors and remaining limitations

All 17 original tests passed in 17.53 seconds; all 46 added tests passed in 13.66 seconds. Controlled LLM/MCP mocks are labelled separately from real MCP, retrieval and model executions.

Initial errors/fixes: sandbox DNS blocked the clone (approved network retry succeeded); Docker daemon was stopped (native compatible runtime used); the initial generic-distance suspicion was disproved by installed wrapper behavior and numeric evidence; Ollama Python Client has no version() method (used its actual HTTP /api/version endpoint); the small model copied output placeholders/chunk IDs and modified quotations (separate decision/final prompts, source labels, final schema and quote verification); a compound/challenge final skipped deferred requests (generic deferred-action check added). All are documented without fabricated outputs.

Limitations: quotation matching establishes provenance, not relevance, semantic completeness or correct missing-information classification. The small model may repeat a rejected final instead of repairing it. Context can grow within the maximum bound and the provider has a finite 8192-token context. Section warning copying creates duplication. Retrieval labels are manual and cover only five questions. Model tags/versions can change; record digests and evaluate again before changing a model. The checklist makes information needs visible, and the named-subject guard prevents transferring permission between subjects. A fallible checker may remain advisory after all cited sources are read; the fallback selects actual paragraph IDs rather than rewriting prices or policies. The relevance checker remains an LLM judgment. A practical next step is to calibrate a separate semantic coverage verifier and a larger labelled question set, rather than assume that a bigger model or another retrieval method is automatically better.

The selected challenge uses an extractive source-ID fallback after the model joined noncontiguous menu passages in a proposed quotation. It is a real nine-decision execution, not a fabricated fluent summary. Paragraph IDs such as faq.txt:p12 are constructed from the full MCP-returned document at answer time. They differ from vector-search chunk IDs such as faq.txt:33. Complete-section expansion keeps negative conditions and allergy warnings attached.

A screen-recording in your own explanation remains required. Use this guide and real terminal output to make it. The project has not been pushed, submitted or emailed.

## Suggested video sequence

1. Show requirements and architecture; state exactly which local model is selected and why.
2. Run Step 1, explain E5 prefixes, vector dimensions, cosine metric and Top K. Show all five retrieval questions and the actual comparison table.
3. Show raw initialize / initialized / tools/list / tools/call and all tool schemas. Trace a request ID through the actual response.
4. Run one-shot interactively for the five topics. Explain the original successful dog answer and the missing-information failure/safeguard comparison.
5. Open run_agent, point to the actual loop, decision, validation, action, observation, history and stop branches. Execute the exact challenge and show every iteration. Discuss any failed run honestly.
6. Show simple/compound/unavailable/max-step runs, controlled failure tests, report and compliance matrix. Explain the true limitations and improvement proposal.

## Viva questions and defensible answers

| Question | Answer |
|---|---|
| Why use a fictional café? | Its details are in the supplied corpus, so a correct answer should depend on retrieval rather than pretrained general café knowledge. |
| What is an embedding? | A numeric representation produced by a model. Here each text becomes a 384-dimensional E5 vector. |
| Why multilingual E5? | It is the starter's chosen model and supports cross-language semantic retrieval, demonstrated by the Japanese query over English files. |
| What do passage/query prefixes do? | They match E5's retrieval training convention for stored documents and search questions. |
| What does Chroma store? | Vectors, IDs, text and metadata; its query returns ranked nearest records and distances. |
| What is the actual distance? | Cosine in the verified collection, selected by the installed embedding wrapper; manual and reported values agree. |
| Is distance a probability? | No. Even a question with no answer gets a nearest neighbor. |
| What does Top K do? | It limits how many nearest records are returned. More can improve coverage but increase irrelevant context. |
| Did chunking improve precision? | Not in this five-question K=3 test. Precision stayed 0.40 and coverage 1.00; mean text decreased 68.8%. |
| Why section boundaries? | The corpus already has clear headings. Intact sections preserve related item descriptions and policy caveats. |
| How are allergy warnings retained? | Food/dietary chunks carry the complete shared-kitchen warning with explicit allergens.txt provenance. |
| Does MCP search documents? | No. MCP standardizes discovery/invocation; E5 and Chroma implement the search. |
| What does initialized do? | The client notifies the server that initialization is complete; no ID means no matching response is expected. |
| What is stdio transport? | Newline-delimited JSON-RPC between a client and a server subprocess over stdin/stdout. |
| Who executes a tool? | Python after validation, using session.call_tool; the LLM only proposes the name/arguments. |
| Why no LangChain? | The assignment explicitly requires a visible Python decision loop, so no agent framework hides it. |
| What is one-shot versus iterative? | One-shot retrieves once then generates; iterative decisions receive observations and can choose more actions before a final. |
| Are iterations the same as tool calls? | No. One decision may request several calls or a final; this application executes at most one action per decision and records deferred calls. |
| Why tool_name rather than tool_call_id? | That is the actual installed Ollama message format. The provider's schema has no OpenAI-style tool-call ID field. |
| Are cats allowed? | Only an explicit relevant source could confirm that. Dog permission does not establish cat permission. |
| Can you guarantee allergy safety? | No. The documents explicitly warn about shared surfaces and inability to guarantee freedom from traces. |
| How do you prove a final fact is supported? | The app accepts only quotes present in successfully retrieved text for that source, then displays provenance. Completeness remains a limitation. |
| What happens on an invalid tool? | Validation returns an error observation; repeated failures reach a safe stop instead of executing an arbitrary function. |
| What prevents endless calls? | A maximum decision count, duplicate tracking and consecutive-error stopping. |
| Did you train the LLM? | No. This is retrieval plus local inference; document facts stay in the corpus and Chroma index. |
| Are mocked tests evidence of a live working LLM? | No. They prove controlled application behavior; live model/MCP runs are saved separately. |
| What is a genuine failure? | The 1.7b model omitted cat policy and skipped deferred searches; an unguarded EV answer inferred a negative policy. These failures are preserved. |
| What would you improve next? | Add independently evaluated task-coverage checks and more labelled questions; measure a stronger model rather than claim automatic gains. |

## Rubric-to-code/evidence mapping

Read COMPLIANCE_MATRIX.md for all 20 original requirement rows, statuses, file/function links, evidence and remaining issues. Part A is weighted 20; B 20; C 15; D 35; explanation/evidence 10. Code/evidence completion is separate from your required recorded explanation.
