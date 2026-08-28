## 2026-08-28 - Client-Side Multi-Language Tab Caching
**Learning:** Wiping `state.cache = {}` on language change forced redundant backend translation/generation calls when users switched back to previously visited languages. Keying frontend cache by `${lang}:${tab}` eliminates unnecessary network requests and provides instant tab rendering.
**Action:** When handling multi-language data client-side, composite cache keys with the active language (`${lang}:${tab}`) instead of invalidating the entire cache store on language change.
