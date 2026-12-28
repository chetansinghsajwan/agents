---
name: designing-mobile-ui
description: Designs and reviews the mobile (phone) layout of an app, including navigation, the bottom tab bar, the sidebar drawer, touch targets, tap feedback, safe areas and sticky bars. Use when adding or changing a mobile or responsive screen, a bottom nav, a tab bar, a hamburger menu or a drawer, or when reviewing a UI for phones. General code style is in the writing-code skill.
---

# Designing mobile UI

## Choosing the navigation

- Put at most 4 tabs in the bottom tab bar, never 5 or more.
- Pick the 4 places the user opens most often as the tabs. Ask the owner when it is not clear which 4.
- Put every other place in a sidebar drawer. Never add a 5th tab, a "More" tab or a scrolling tab bar.
- Open the drawer from a menu button in a top bar, at the left. Never hide the only way to reach the drawer behind a swipe.
- Keep one list of places in the code. Mark each place that is a tab, show the tabs in the bar, and show the places that are not tabs in the drawer.
- Use the same name and the same icon for a place in the tab bar, the drawer and the desktop sidebar. Rename a place everywhere or nowhere.
- Pick an icon that stands for the place, never for one of its views. A tasks place gets a check icon, not a board icon, because the board is only one view of it.

## Building the tab bar

- Fix the bar to the bottom of the screen and show it only on phones.
- Show an icon of 22px on every tab, with no visible label. Keep the name as visually hidden text, so a screen reader announces it.
- Mark the current tab with `aria-current="page"` and a darker icon. Slide a soft pill (`border-radius: 999px`) behind the current icon on a change.
- Keep the bar borderless, on the page background, with the icons spread evenly (`justify-content: space-around`).
- Pad the bottom by `max(0.5rem, env(safe-area-inset-bottom))`, so the bar clears the home indicator.
- Keep the current tab in the bar while its page is open, and keep a sub-page of a tab under that tab.
- Reserve room for the bar: add at least 5.5rem of bottom padding to the page content.

## Building the drawer

- Make the drawer 17rem wide at most and 85vw at most, and slide it in from the left in under 250ms.
- Put a scrim behind it. Close the drawer on a tap of the scrim, on its close button, on the Escape key and on every navigation.
- List in the drawer only the places that are not tabs, then the user and the sign-out button.
- Hide a closed drawer from the accessibility tree with `visibility: hidden`, delayed until the slide ends.
- Keep the drawer's open state out of storage. A phone always starts with the drawer closed.

## Sizing touch targets

- Make every tap target at least 44px by 44px, with at least 8px between two targets.
- Set the font size of a text field to 16px or more, because a smaller size makes iOS zoom the page on focus.
- Replace hover with a visible pressed state. Never put an action only behind hover or right-click.

## Giving touch feedback

- Remove the browser's tap flash, the light blue box with sharp corners, with `-webkit-tap-highlight-color: transparent` on `*`. Show the pressed state with your own style instead.
- Stop button labels from being selected on a touch or a long press. On buttons, links, `summary` and elements with a `button`, `tab`, `menuitem` or `option` role, set `user-select: none` and `-webkit-touch-callout: none`.
- Set `touch-action: manipulation` on the same elements, so a tap has no double-tap-zoom delay.
- Keep text a user may copy, such as a note, a title in a detail view or a field value, selectable. Never set `user-select: none` on the page body.
- Put these rules in the global base stylesheet once, never per component.

## Laying out the page

- Stack the controls of a page header in rows that wrap. Give a search field the full row.
- Use a top bar of 3rem when the page needs the menu button. Offset every sticky header by the bar height through one CSS variable, such as `--bar-height`, and set it to `0px` on wide screens.
- Never scroll a page sideways. Scroll a wide table or board inside its own container.
- Test at 360px and 430px wide, in portrait, and with the on-screen keyboard open on a page with a text field.
- Respect `prefers-reduced-motion`: drop slides and fades to an instant change.

## Checking a mobile design

Report one finding per line, then ask before fixing:

```text
1. <screen or file>: <problem>. Fix: <change>.
```

Check these in order: the tab count, that every other place is in the drawer, the safe-area padding, the target sizes, the tap flash and label selection, the sticky offsets, and the label and icon match across the tab bar, the drawer and the desktop sidebar.
