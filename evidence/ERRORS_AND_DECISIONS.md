# Actual errors, failed experiments and final decisions

These are observed outcomes, not fabricated successful executions. The selected demonstrations are identified in `final_runs.json`; other model runs are calibration/failure evidence.

| Observed issue | Evidence | Resolution / limit |
|---|---|---|
| Sandbox DNS blocked the initial Git clone | setup/inspection.txt | Approved network execution downloaded the required public starter commit |
| Docker socket was inaccessible, then daemon confirmed stopped | setup/inspection.txt | Used isolated native Python and native Ollama/Metal; container execution remains unverified |
| Shell default Python 3.10 was below project >=3.11 | setup/inspection.txt | Used installed Python 3.12.4; changed interpreter pin 3.14 to 3.12 |
| Chroma generic L2 default seemed inconsistent with course cosine comments | part_a/metric.json; starter.txt | Actual embedding wrapper selects cosine; manual calculation matched. No metric change was needed |
| Bundled Python lacked PyMuPDF/fitz | setup/inspection.txt | Used pypdf extraction and Poppler rendering |
| Ollama Python Client had no version() method | setup/inspection.txt | Used actual GET /api/version; versions recorded |
| Small model copied JSON placeholders, chunk IDs and altered quotes | part_c/guarded_initial.json; guarded_second.json; guarded_third.json | Separate selection/generation prompts, readable source labels, schema-constrained one-shot generation, exact quote verification |
| Unguarded model inferred that no EV charger exists | part_c/missing_before.json | Unsupported negative policy; quote/relevance gates abstain rather than assert a café policy |
| Original-model challenge omitted cats/deferred searches | part_d/challenge_initial.json; challenge.json | General deferred-action guard, observable task checklist and explicit named-subject abstention |
| Duplicate calls in one model batch could leave spurious deferred work | intermediate challenge logs; final regression test | Completed action keys prevent a duplicate batch call becoming pending work |
| Initial greedy sampling was inappropriate for Qwen thinking mode | setup/inspection.txt | Corrected to documented sampling; initial setting was an implementation mistake, not a model benchmark |
| Generic qwen3:4b was actually Thinking-2507 | setup/thinking4b_identity.json; qwen4b_runtime.json | Explicit Instruct-2507 model chosen after metadata/official tag verification |
| API think=False and old hybrid soft switch did not resolve Thinking-only budget exhaustion | part_d/challenge_planned.json; diagnostic console logs | Model variant change, bounded request budgets/retry; original model retained for baseline |
| A template-only local alias did not solve the variant mismatch | setup/template_probe.json; failed_template_modelfile.txt | Failed experiment, not part of the recommended runtime; no project fine-tuning occurred |
| Quote-index coverage map was brittle | part_d/challenge_instruct.json; challenge_selected.json | Removed extra map. Final contract is evidence quotations plus unavailable topics |
| Planner initially mixed companion permission with every topic | part_d/challenge_final_verified.json | Explicit factual needs and admission subjects are now separate lists; app constructs subject-permission needs |
| Relevance checker vetoed honest unknowns or even correct menu quotations | part_d/challenge_accepted.json; challenge_evaluated.json; challenge_evidence_limit.json | Scoped checks; after a real follow-up and complete inspection of cited sources, checker objections remain advisory. Source quotation and named-subject safeguards always remain active |
| Poppler lacked a writable font configuration/cache | setup/inspection.txt | Workspace-local fontconfig and cache; final PDF rendered and visually reviewed |

Some diagnostic runs were interrupted when a confirmed bug or incompatible variant made continuation uninformative. Their console logs record KeyboardInterrupt/exit codes; they are not marked passed. Private model thinking is not included in exported histories. The failed template probe retains lengths/status only, not generated reasoning.

The relevance checker is an LLM judgment and can over-refuse. Exact quote checks prove provenance, not complete semantic coverage. Named-subject matching is conservative and may abstain on synonyms. Source policies about cats and precise seating arrangements must not be invented. A practical next step is explicit policy clarification from an authoritative source plus a separately evaluated semantic checker.

## Final extractive fallback

A verified nine-iteration challenge read the full FAQ, menu and allergy documents after the initial section results were insufficient. The model's proposed food quotation combined noncontiguous menu passages, so the strict quotation gate rejected it. The final implementation offers a constrained selection of existing paragraph IDs. The model selects IDs only; Python renders the actual paragraphs, expands complete sections and keeps the shared-kitchen note. Unknown IDs fall back to full real sources. Selection is answer postprocessing, not an extra tool-decision iteration. The final challenge records both the raw selected IDs and the application-expanded IDs. Cat permission remains explicitly unconfirmed.


## Final delivery verification

The final one-shot profile uses the lightweight relevance checker; its six recorded cases are selected in final_runs.json. The iterative agent uses the detailed checker. The nine-decision challenge rejected a noncontiguous menu quotation, then selected only real paragraph IDs from full MCP-returned sources. Whole-section expansion retained allergy conditions and the complete shared-kitchen warning. This is an extractive fallback, not a claim of reliable fluent synthesis. Additional real simple/compound/missing/max-step runs and interactive input completed on the final profile. Final test_results.txt records 17 original and 46 added passing tests. An optional service-verification approval initially timed out; the one permitted shorter retry completed successfully.
