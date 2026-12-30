---
name: designing-mobile-ui
description: Designs and reviews the mobile (phone) layout of an app, including navigation, the bottom tab bar, the sidebar drawer, touch targets, tap feedback, safe areas and sticky bars. Use when adding or changing a mobile screen, a bottom nav, a tab bar, a hamburger menu or a drawer, or when reviewing a UI for phones. Responsive layout, design tokens, typography, color and accessibility are in the designing-web-ui skill. General code style is in the writing-code skill.
---

# Designing mobile UI

## Choosing the navigation

- Put at most 4 tabs in the bottom tab bar, never 5 or more.
- Pick the 4 places the user opens most often as the tabs. Ask the owner when it is not clear which 4.
- Put every other place in a sidebar drawer. Never add a 5th tab, a "More" tab or a scrolling tab bar.
- Space the tabs with `justify-content: space-evenly`, never `space-around`. `space-around` makes the gap at each screen edge half the gap between tabs.
- Open the drawer from a menu button in a top bar, at the left. Never hide the only way to reach the drawer behind a swipe. A swipe cannot be seen, so users do not find it, and it clashes with the system back gesture at the screen edge.

## Giving touch feedback

- Remove the browser's tap flash, the light blue box with sharp corners, with `-webkit-tap-highlight-color: transparent` on `*`. Show the pressed state with your own style instead.
- Stop button labels from being selected on a touch or a long press. On buttons, links, `summary` and elements with a `button`, `tab`, `menuitem` or `option` role, set `user-select: none` and `-webkit-touch-callout: none`.
- Set `touch-action: manipulation` on the same elements, so a tap has no double-tap-zoom delay. Without it a mobile browser waits to see whether a second tap follows, and every tap feels slow.
- Keep text a user may copy, such as a note, a title in a detail view or a field value, selectable. Never set `user-select: none` on the page body.
- Put these rules in the global base stylesheet once, never per component.
