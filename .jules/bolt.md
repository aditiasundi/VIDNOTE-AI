## 2026-09-02 - Language-Aware Frontend Tab Caching

**Learning:** Resetting `state.cache` on language change forces repeated translation network requests to the backend (`/api/translate/...`) when users toggle between previously viewed languages. Using language-keyed entries (e.g. `${lang}:${tab}`) retains translated responses client-side and makes language toggling instant (0ms latency).

**Action:** Key client-side content caches by language or context identifier (`${lang}:${tab}`) instead of clearing cache on configuration changes.
