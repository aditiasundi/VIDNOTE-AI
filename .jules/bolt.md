## 2026-08-21 - Hierarchical Language Caching in Single-Page Application

**Learning:** Clearing the client-side state cache on language change caused redundant API requests and skeleton loading flickering when users toggled between previously loaded languages or viewed language-agnostic resources like transcripts. Scoping cache keys as `${lang}:${tab}` (and `"transcript"` for transcripts) completely eliminates repeated roundtrips.

**Action:** Structure client-side state caches by language hierarchy (`${lang}:${tab}`) so UI state transitions across languages are instant (0ms delay).
