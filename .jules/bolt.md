## 2026-03-31 - Hierarchical Language Caching for Frontend Multi-Tab Web Apps
**Learning:** In multi-language applications where translation endpoints are separate from content generation endpoints, flat client caches wiped on language switch create redundant API requests when toggling between previously translated languages or viewing language-independent content like raw transcripts.
**Action:** Key client-side content cache hierarchically by language (`state.cache[lang][tab]`) and store language-independent assets separately (`state.transcript`).
