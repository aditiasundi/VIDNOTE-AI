## 2026-03-30 - Language-Aware Frontend Tab Caching

**Learning:** Clearing `state.cache = {}` on language change caused VidNote AI to wipe both language-independent transcripts (`transcript`) and previously generated study tabs across languages, forcing redundant `/api/generate` and `/api/translate` network calls when toggling back and forth between languages.

**Action:** Key generated tab content using `${state.lang}:${tab}` and preserve language-agnostic `"transcript"` under its own key in `state.cache`. Avoid wiping `state.cache` on language selection changes to ensure instant 0ms cached tab switching.
