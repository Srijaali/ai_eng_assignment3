# Final compliance matrix

Primary source: both pages of assignment-03.pdf, requirements 1–20. Expanded user instructions were also mapped in IMPLEMENTATION_PLAN.md. Status is for the complete wording of each requirement, including video where explicitly required. Code/terminal verification is separate from the student-recorded explanation.

| Requirement | Status | Implementation file/function | Test or evidence | Remaining issue |
|---|---|---|---|---|
| 1. Run vector DB example | Completed and verified | steps/01_chromadb.py:main | evidence/part_a/starter.txt | None for the verified execution |
| 2. Explain loading, embeddings, storage and search in report/video | Partially completed | src/server/indexer.py:index_documents; report page 1 | evidence/part_a/index_baseline.txt; DEMO_PREPARATION.md | Student video explanation remains |
| 3. Test five retrieval questions and assess relevance in video | Partially completed | tools/evaluate_retrieval.py:CASES/main | evidence/part_a/documents.json; chunks.json | Five actual queries verified; video remains |
| 4. Explain E5/vector DB/similarity/Top K and semantic example | Partially completed | tools/evaluate_retrieval.py; report page 1 | evidence/part_a/metric.json; semantic.json; semantic_search_comparison.md | Written/terminal evidence verified; video remains |
| 5. Implement and compare one retrieval improvement | Partially completed | src/server/retrieval.py:section_chunks/index_chunks | evidence/part_a/comparison.json; retrieval_comparison.md; tests_assignment/test_retrieval.py | No precision gain measured; video explanation remains |
| 6. Study/execute raw JSON-RPC | Completed and verified | steps/02_mcp_raw.py; tools/capture_protocol.py | evidence/part_b/raw_jsonrpc_trace.txt; wire.jsonl | None for the verified execution |
| 7. Explain initialization, tools/list and tools/call | Partially completed | report page 2; DEMO_PREPARATION.md | evidence/part_b/wire.jsonl | Video remains |
| 8. Run MCP SDK implementation | Completed and verified | steps/03_mcp_sdk.py:main | evidence/part_b/mcp_sdk_trace.txt | None for the verified execution |
| 9. Identify server, client and at least two tools | Partially completed | src/server/main.py; src/client/assignment.py | evidence/part_b/tools.json; report page 2 | All four tools explained; video remains |
| 10. Trace tool call and sanitized request/response | Partially completed | tools/capture_protocol.py:main | evidence/part_b/wire.jsonl; report page 2 | Complete real exchange included; video remains |
| 11. Distinguish MCP interface from retrieval functionality | Partially completed | README.md; report page 2 | DEMO_PREPARATION.md; live MCP tests | Video remains |
| 12. Run LLM RAG example | Completed and verified | steps/04_rag.py:main | evidence/part_c/starter.txt | None for the verified execution |
| 13. Ask five different café questions in video | Partially completed | src/client/assignment.py:QUESTIONS; one_shot | evidence/final_runs.json selects the actual suite | Actual five-question executions recorded; video remains; inspect model limitations |
| 14. Explain user/tool/context/LLM sequence | Partially completed | src/client/agent.py:one_shot; report page 3 | Selected Part C JSON contains tool/arguments/context/final | Video remains |
| 15. Test truly absent information and record behavior | Partially completed | src/client/agent.py:grounded_final; one_shot | evidence/part_c/missing_before.json; selected guarded suite; missing comparison | Unsupported unguarded negative claim observed; safeguard/model limitations documented; video remains |
| 16. Implement explicit Python ReAct loop without framework | Completed and verified | src/client/agent.py:run_agent | evidence/assignment_tests.txt; selected live challenge | None for the verified execution |
| 17. LLM chooses action; application executes tool | Completed and verified | run_agent -> validate_action -> execute_action -> session.call_tool | Selected live trace and controlled validation tests | None for the verified execution |
| 18. Return observations and allow multiple calls | Completed and verified | src/client/agent.py:run_agent; deferred action tracking | Selected challenge; history/multiple-iteration tests | None for the verified execution |
| 19. History, max iterations, invalid names/arguments/errors | Completed and verified | src/client/agent.py; tests_assignment/test_agent.py | evidence/assignment_tests.txt; controlled_failures.json; live max-step run | Mocks explicitly labelled; live transport tested separately |
| 20. Grounded synthesis, distinguish confirmed/unknown, no invented policies | Completed and verified | src/client/agent.py:grounded_final/run_agent | Selected actual challenge and manual assessment | Verified selected demonstration; quote matching does not independently prove semantic completeness for arbitrary future questions |

## Additional demonstration and deliverable requirements

| Requirement | Status | Implementation / evidence | Remaining issue |
|---|---|---|---|
| Separate baseline and improved reproduction | Completed and verified | server.indexer; server.retrieval; tools/evaluate_retrieval.py | None |
| Actual semantic vs keyword comparison | Completed and verified | evidence/part_a/semantic.json | Exact matching only; not a comparison against BM25 |
| Challenge has >=3 real model decisions | Completed and verified | evidence/part_d/challenge_final_verified.json | Actual decisions: 9 |
| Challenge investigates cats, outdoors, food, allergy and completes | Completed and verified | evidence/part_d/challenge_final_verified.json | Nine real decisions. A proposed quotation joined noncontiguous menu passages and was rejected. The paragraph-ID fallback rendered original whole source sections: terrace context, food options, allergy conditions and the shared-kitchen warning. Cat permission remains unconfirmed; no seating guarantee is invented. |
| Live simple, compound, absent-information and max-limit runs | Completed and verified | evidence/final_runs.json; evidence/part_d | Each run evaluated individually; failed original-model experiments retained |
| Controlled failure cases and explicit mock distinction | Completed and verified | tools/demo_failures.py; evidence/part_d/controlled_failures.json | None |
| Tests: original plus new | Completed and verified | evidence/original_tests.txt; assignment_tests.txt | All 17 original tests passed in 17.53 seconds; all 46 added tests passed in 13.66 seconds. Controlled LLM/MCP mocks are labelled separately from real MCP, retrieval and model executions. |
| Report editable source and 2–4 page PDF | Completed and verified | report/ASSIGNMENT_REPORT.html; ASSIGNMENT_REPORT.pdf; evidence/setup/report_verification.txt | Editable HTML; PDF rendered/inspected |
| Detailed implementation/viva walkthrough | Completed and verified | DEMO_PREPARATION.md | Generated from inspected code and selected actual runs |
| Actual commands, errors, fixes, versions and diff | Completed and verified | evidence/setup; logs with COMMAND and EXIT CODE; SOURCE_CHANGES.patch | None |
| Video demonstration explaining Parts A–D | Not completed | DEMO_PREPARATION.md provides the recording sequence | The student still needs to record their own demonstration/explanation |
| No push, paid API or submission | Completed and verified | Only local source changes, testing and free native inference used | No remote publication/submission performed |

## Honest completion boundary

The runnable project, report, tests and genuine traces are delivered. The recorded student demo is outstanding. Model behavior is not guaranteed: the source-quotation gate verifies provenance but not every semantic implication or missing-information classification. Failed smaller-model runs are retained and are not presented as completed challenge answers.
