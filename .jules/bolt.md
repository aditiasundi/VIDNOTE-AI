# Bolt's Journal - Critical Learnings & Performance Tracker

Your journal is NOT a log - only add entries for CRITICAL learnings that will help you avoid mistakes or make better decisions.

## 2025-02-15 - [Hierarchical and Independent Frontend Caching for Transcripts and Translations]
**Learning:** In a single-page app utilizing third-party endpoints or LLM APIs (like OpenAI for translating dynamic study materials), clearing the entire cache on user language change is a performance anti-pattern. If a user toggles between English and Hindi, they shouldn't trigger duplicate network requests or API calls for content they already fetched. Furthermore, some content types (like the raw transcript) are language-independent and should never be re-fetched when translating other tabs. By designing a nested cache `state.cache[lang][tab]` and extracting the raw transcript to its own dedicated cache key `state.transcript`, we can ensure instant toggles and save up to 100% of redundant translation or transcript endpoint overhead.
**Action:** Always structure your frontend caching hierarchically when working with multi-language setups, and isolate language-independent resources from language-dependent resources.
