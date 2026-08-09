# Bolt's Performance Journal

## 2025-02-13 - [Hierarchical Cache for Translated and Static Assets]
**Learning:** Cleardown of client-side cache on user-state transition (such as language toggling) induces substantial network overhead and re-invokes expensive/slow downstream AI generation and translation APIs. By transitioning to a hierarchical key structure (`cache[lang][tab]`) and isolating language-agnostic data (like `transcript`), we eliminate redundant API and server traffic, turning a slow network fetch into a 0ms local client cache hit.
**Action:** Always map caches to their hierarchical dependencies (e.g., locale, query parameters, or resource IDs) rather than using a single global map that gets invalidated eagerly on state change. Keep static, locale-independent metadata in a separate cache block so they are never invalidated by translation actions.
