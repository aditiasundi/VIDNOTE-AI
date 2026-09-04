# Bolt Performance Journal

## 2026-09-04 - Multi-language Tab Caching in Frontend State
**Learning:** `state.cache` was previously wiped completely on every language selection change (`state.cache = {}`), forcing re-fetches and redundant translation/generation API calls even when toggling back to previously loaded languages.
**Action:** Key cache entries by `${state.lang}:${tab}` (and `"transcript"` for language-independent transcript content) so toggling between languages serves instant responses from frontend memory without network requests.
