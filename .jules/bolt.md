## 2026-08-25 - Frontend Multi-Language Tab Caching
**Learning:** Clearing `state.cache` when changing language forced redundant network calls for previously generated translations as well as language-independent transcripts.
**Action:** Key frontend cache items as `${lang}:${tab}` (and `transcript` separately) to preserve responses across language toggles and render cached tabs instantly.
