## 2026-03-31 - Frontend Language State Caching Pattern
**Learning:** In `static/js/script.js`, clearing `state.cache = {}` on language change forced redundant server requests even for previously rendered tabs and language combinations, including the language-agnostic transcript.
**Action:** Key `state.cache` using `${lang}:${tab}` (and `"transcript"` for transcript) and preserve cache on language changes to make language toggling instantaneous (0ms) and eliminate duplicate network requests.
