# Bolt's Journal

## 2025-02-18 - Hierarchical Client-Side Caching for Translations
**Learning:** In a single-page education application where users frequently toggle between different languages and tabs, clearing the client cache on language change forces redundant backend/AI calls when switching back to already-viewed states. Grouping the cache by language code (`state.cache[lang][tab]`) ensures instantaneous language transitions (0ms latency) and completely eliminates redundant API calls to expensive translation endpoints.
**Action:** Always structure state caches hierarchically by dimensions like language/user-preference to preserve previously generated resources when toggling state.
