# Selected submission evidence

`final_runs.json` selects the canonical actual model demonstrations. `test_results.txt` records the final 17 original and 46 added passing tests. Controlled failures are explicitly mocked; model runs and MCP wire capture are genuine executions.

- Part A: baseline/chunk JSON results, relevance comparison, cosine metric and semantic example.
- Part B: actual JSON-RPC wire trace, tool schemas and raw/SDK execution logs.
- Part C: selected six-question suite, interactive input, original example and unguarded missing-information failure.
- Part D: nine-decision challenge, full observations, original-source verification and extra simple/compound/missing/max-step demonstrations.
- Setup: verified environment/model versions, GPU device, source hashes and report review.

Duplicate historical experiments, cache files and verbose setup diagnostics were removed for submission. ERRORS_AND_DECISIONS.md preserves the account of development limitations; some historical filenames it mentions are not included. No private model thinking is exported. The video must be supplied separately.
