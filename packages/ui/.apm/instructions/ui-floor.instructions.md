---
description: "Floor for every UI change: keyboard and screen-reader access, distinct loading, empty and error states, and React state without effect workarounds."
applyTo: "**/*.{tsx,jsx,vue,svelte,html}"
---

# UI floor

Where the project's own frontend rules differ, follow the project. Every control and view you add or change meets these:

- It works by keyboard and screen reader, including tooltips, focus, status and error messages, and selected states.
- Loading, empty and failed are three distinct states. An action is disabled or marked stale while its data loads, and is safe against a second click.
- React state is derived during render, not copied or synchronised with an effect. Work caused by a user event starts in that event's handler.
