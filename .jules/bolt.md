# Bolt's Journal

⚡ Performance-focused learning journal.

## 2026-08-07 - [Hierarchical Cache-by-Language Optimization]
**Learning:** In highly interactive multi-tab applications (like study tools with translation), caching content at a single flat layer is an anti-pattern when users frequently switch languages or toggle back-and-forth between tabs. A single flat cache misses the opportunity to retain previously translated content, leading to redundant, expensive AI generation/translation backend requests and laggy user experience.
**Action:** Implement hierarchical/multilevel client-side caches (e.g., `state.cache[lang][tab]`) for localized views to ensure instant, sub-millisecond page toggling and zero redundant API roundtrips.
