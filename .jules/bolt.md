## 2025-05-18 - Hierarchical Frontend Language Caching
**Learning:** In VidNote AI, resetting `state.cache` on language change forced unnecessary network requests for both language-dependent tabs and the language-independent transcript when switching back to previous languages.
**Action:** Always maintain hierarchical caching (`state.cache[lang][tab]`) for language-dependent AI generated data and isolate language-agnostic data (`state.transcript`) in frontend state.
