# Bolt's Performance Journal

This journal is used to log critical learnings regarding performance optimizations.

## 2025-02-14 - Initial Setup
**Learning:** Initializing the Bolt performance journal. No critical performance learnings yet.
**Action:** Ready to investigate and optimize.

## 2026-08-12 - Language-Independent and Hierarchical Language Caching
**Learning:** In applications utilizing multi-language translations of dynamically generated AI contents, caching must be structured hierarchically (`state.cache[lang][tab]`) rather than globally across all languages. Additionally, static language-independent elements (like the video transcript) should be stored in their own persistent structure to avoid redundant network requests when switching back and forth between languages. This results in instant language switching (0ms backend latency) instead of triggering redundant, costly translation API calls or skeleton screens.
**Action:** Always design caching structures to map explicitly to user state contexts (like current selected language or tab) when implementing multi-language and multi-tab single-page applications.
