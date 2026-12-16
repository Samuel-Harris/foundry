---
description: "Floor for every UI change: keyboard and screen-reader access, distinct loading, empty and error states, and React state without effect workarounds."
applyTo: "**/*.{tsx,jsx,vue,svelte,html}"
---

# UI floor

Where the project's own frontend rules differ, follow the project. Check every control and view you add or change against these before you hand off.

## Accessibility

- A tooltip or hover card opens on keyboard focus too. Its trigger is a focusable element, never a `span`, `div` or natively `disabled` control; never use a native `title` for text a user needs.
- Never remove a focus outline (`outline-none`, `ring-0`) without a visible `focus-visible` replacement, and keep focus on a sensible element when the control a user acted on re-renders or unmounts.
- Loading, status and error text sits in a live region (`role="status"` or `role="alert"`), and field errors are tied to their input with `aria-describedby`.
- Keep `aria-label` and `aria-expanded` when you swap an icon or component, expose a selected or active state to assistive technology, not only through styles or `data-*`, and give every pointer interaction a keyboard path.
- Alt text describes what the image shows, not the heading or control name; mark decorative images `alt=""`, and update alt text when you replace an image.

## Async states

- Loading, empty and failed are three states. Never render the empty state, a "none" value or a fallback while data is still loading or after a fetch failed. Check the data library's real loading flag, including for a query that is disabled or has not started.
- While an action's data is loading or refetching, disable the action or mark it stale, and make its handler safe against a second click.

## React state

- Derive a value during render, or with `useMemo`, instead of copying props or other state into state or a ref with an effect.
- Never call a state setter during render. Start work caused by a user event in that event's handler, not in an effect that waits for its result.
