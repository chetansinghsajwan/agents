---
name: designing-web-ui
description: Designs and reviews web UI in any framework (React, Svelte, Vue or plain HTML and CSS), including layout, spacing, typography, color, theme tokens, dark mode, component states, accessibility and responsive layout. Use when building, styling or reviewing a web page, screen or component, choosing a spacing or type scale, adding dark mode, making a layout responsive, or checking contrast and keyboard access. Phone navigation, touch feedback and safe areas are in the designing-mobile-ui skill. Terminal UIs are out of scope. General code style is in the writing-code skill.
---

# Designing web UI

These rules hold in every framework. Write them as CSS and HTML, not as framework-specific APIs.

To build or change a layout that must work across screen sizes, read `references/responsive.md`. Every web UI must, so read it for any new page or layout.

## Setting up design tokens

- Define every color, space, radius, font size and shadow once, as a CSS custom property on `:root`. Never write a raw hex color or px space inside a component.
- Name tokens by role, not by value: `--color-text-muted`, `--color-surface`, `--color-danger`, never `--gray-500` in a component. Keep the raw palette (`--gray-500`) only as the source the role tokens point to.
- Put the tokens in one global stylesheet, loaded once. Never redefine them per component.

## Setting spacing and layout

- Use a 4 px base spacing scale: `4, 8, 12, 16, 24, 32, 48, 64, 96`. Never use a value outside the scale.
- Space related items closer than unrelated ones. The gap inside a group is smaller than the gap between groups.
- Set spacing with `gap` on the flex or grid parent, not with margins on the children.
- Cap the content width with `max-width` (about `72rem` for a page, `65ch` for running text) and center it with `margin-inline: auto`.
- Use CSS grid for two-dimensional layout and flexbox for a single row or column. Never position layout with `position: absolute` or fixed heights.
- Align everything to a small set of edges. Each extra left edge reads as a new group.
- Use `box-sizing: border-box` on `*, *::before, *::after` in the global base stylesheet.

## Setting typography

- Set the root font size to the browser default (`100%`), never in px, so the user's own font size setting still works. Size text in `rem`.
- Use a type scale of at most 6 sizes, for example `0.75, 0.875, 1, 1.25, 1.5, 2 rem`. Never invent a size outside it.
- Set body text to at least `1rem` and a line height of `1.5`. Set headings to a line height of `1.1` to `1.3`.
- Keep running text between 45 and 75 characters a line with `max-width: 65ch`.
- Use at most 2 font families and 3 weights (for example 400, 500 and 700).
- Show hierarchy with size, weight and color together, not with size alone.
- Use `font-variant-numeric: tabular-nums` for numbers in tables, prices and counters, so digits line up.

## Choosing color and theme

- Meet WCAG AA contrast: 4.5:1 for body text, 3:1 for text at 24 px or larger (or 19 px bold), and 3:1 for icons, borders of inputs and focus rings.
- Never show meaning by color alone. Pair red and green with an icon, a label or a sign (`+`, `-`).
- Use one accent color for primary actions. Give danger, warning, success and info one color each.
- Support dark mode with the same role tokens: redefine their values under `@media (prefers-color-scheme: dark)` and under a `[data-theme="dark"]` attribute for a manual toggle. Never write a second set of component styles.
- Set `color-scheme: light dark` on `:root`, so form controls and scrollbars follow the theme.
- In dark mode, use dark gray surfaces (around `#121212`), not pure black, and show elevation with lighter surfaces, not shadows.

## Designing component states

- Give every interactive element these states: default, hover, focus-visible, active and disabled. Give every view that loads data these states: loading, empty and error.
- Show focus with `:focus-visible` and an outline of at least 2 px in a color with 3:1 contrast. Never remove the outline without a replacement.
- Wrap hover styles in `@media (hover: hover)`, so touch screens do not keep a stuck hover state.
- Show a disabled control with lower contrast and `cursor: not-allowed`. Explain why it is disabled when the reason is not obvious.
- Show a loading state only after about 300 ms, so fast loads do not flash. Use a skeleton in the shape of the content, not a spinner, for content that fills a layout.
- Write empty states that say what is missing and give the action that fills it.
- Write error messages that say what went wrong and how to fix it. Put a form field's error next to the field.
- Keep the layout still when a state changes: reserve the space for a spinner, an error line or a badge, so nothing jumps.

## Making the UI accessible

- Use the native element for the job: `button` for actions, `a href` for navigation, `label` for every input, `ul` for lists, `table` for tabular data. Never put a click handler on a `div`.
- Give the page one `h1` and headings in order, with no skipped levels.
- Wrap the regions in landmarks: `header`, `nav`, `main`, `footer`.
- Make every action reachable with the keyboard alone, in a focus order that follows the visual order. Never use a positive `tabindex`.
- Give icon-only buttons an `aria-label`. Give informative images an `alt` text and decorative images `alt=""`.
- Make interactive targets at least 24 by 24 px, and 44 by 44 px on touch screens.
- Trap focus inside an open modal, close it with `Escape`, and return focus to the element that opened it. Prefer the native `dialog` element with `showModal()`.
- Respect `prefers-reduced-motion: reduce`: turn off parallax, autoplay and large movement, and keep short fades only.

## Adding motion

- Keep UI transitions between 150 and 250 ms. Use `ease-out` for elements that enter and `ease-in` for elements that leave.
- Animate only `transform` and `opacity`, never `width`, `height`, `top` or `left`, so the browser does not redo layout on every frame.
- Use motion to show where something came from or went, never as decoration.

## Reviewing a web UI

Check the UI against every rule in this file and in `references/responsive.md`. Report one finding per line, then ask before fixing:

```text
1. <file:line or element>: <problem>. Fix: <change>.
```
