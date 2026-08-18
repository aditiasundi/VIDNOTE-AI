# Bolt's Performance Journal - Critical Learnings

## 2026-03-30 - Multi-Language Hierarchical Caching on Client State
**Learning:** In applications where translated content is dynamically requested per tab/view, clearing client state on language toggles creates unnecessary API calls and server latency when users switch back to previously viewed languages. Restructuring client cache hierarchically (`state.cache[lang][tab]`) and keeping language-neutral data (like full transcripts) isolated allows instantaneous toggling and reduces API load to zero for re-visited translations.
**Action:** Always maintain multi-dimensional/hierarchical caches indexed by key parameters (e.g. language, tab ID) in frontend state when API endpoints generate parameterized content.
