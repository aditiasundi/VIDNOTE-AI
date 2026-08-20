
## 2026-08-20 - Hierarchical Frontend Language Caching
**Learning:** Storing tab content flatly in `state.cache[tab]` caused language switches to invalidate the entire cache, forcing redundant translations and network calls when switching back to previously loaded languages or transcripts.
**Action:** Structure frontend cache hierarchically as `state.cache[lang][tab]` and separate language-independent resources (like `state.transcript`) to achieve 0ms language toggling.
