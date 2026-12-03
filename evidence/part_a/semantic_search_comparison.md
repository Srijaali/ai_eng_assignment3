# Executed semantic versus exact keyword comparison

Query: 犬を連れて行ってもいいですか？ (May I bring a dog?).

Exact full-query substring matching over all seven English documents returned 0 hits. Semantic Top 1 returned faq.txt at cosine distance 0.244850695. Its ANIMALS section explicitly permits dogs on the terrace.

The English documents contain no Japanese query string. Cross-language embeddings can retrieve related meaning even without shared surface words. This measures exact substring search, not BM25, token-expanded search or machine translation. The original Step 1 also actually retrieved menu_drinks.txt for a warm/freezing query whose distinctive words were absent from that file. Full actual outputs: semantic.json and starter.txt.
