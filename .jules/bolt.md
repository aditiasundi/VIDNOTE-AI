## 2025-05-18 - Client-Side Multi-Language Response Caching
**Learning:** In VidNote AI, switching languages previously wiped `state.cache` on the frontend, causing unnecessary re-fetches and OpenAI translation API hits even when switching back to a language/tab that was already requested. Keying the cache with `${lang}:${tab}` allows instant switching and eliminates redundant backend/AI calls.
**Action:** Always structure client-side cache keys to incorporate all parameters affecting response content (e.g. language/filters) instead of clearing cache on option changes.
