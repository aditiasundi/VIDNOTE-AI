## 2025-05-18 - Hierarchical Frontend Caching for Multi-Language Tabs

**Learning:** Single-level cache objects indexed by tab name (`state.cache[tab]`) get invalidated completely when users switch languages, forcing unnecessary API re-fetches even if the user switches back to a previously translated or English tab. Additionally, language-independent resources like raw transcripts don't need to be translated or cleared when switching languages.
**Action:** Structure frontend caches hierarchically by language (`state.cache[lang][tab]`) and isolate language-independent state (`state.transcript`). This turns repeat language toggles into instant O(1) memory lookups and eliminates redundant API calls to backend translation endpoints.
