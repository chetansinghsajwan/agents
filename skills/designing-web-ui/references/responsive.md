# Responsive layout

Read this file for any new page or layout, and when changing one. Phone-only patterns (the bottom tab bar, the drawer, touch feedback, safe areas) are in the designing-mobile-ui skill.

## Choosing the approach

- Write mobile-first: the base styles are the narrow layout, and `min-width` media queries add the wider layouts. Never start from desktop and undo it with `max-width` queries.
- Use these breakpoints, defined once: `40rem` (640 px), `48rem` (768 px), `64rem` (1024 px), `80rem` (1280 px). Never add a breakpoint for one device.
- Write breakpoints in `rem`, never in px, so they follow the user's font size.
- Change the layout where the content breaks, not at a device size. Widen the window until something looks wrong, then use the nearest breakpoint from the list.
- Let a layout be fluid between breakpoints. A breakpoint changes the structure (columns, navigation), not every size.

## Sizing fluidly

- Size type and spacing that should grow with the screen with `clamp(min, preferred, max)`, for example `font-size: clamp(1.5rem, 1rem + 2vw, 2.5rem)`. Always put a `rem` term in the preferred value, so zoom still scales the text.
- Size widths in `%`, `fr`, `ch` or `min()`, never in fixed px. Write `width: min(100%, 40rem)` instead of a width plus a max-width query.
- Never set a fixed `height` on a box that holds text. Use `min-height`, so longer text or a larger font grows the box.
- Build card grids that reflow with no media query: `grid-template-columns: repeat(auto-fill, minmax(min(100%, 16rem), 1fr))`.

## Laying out components

- Use media queries for the page layout and container queries for a component's own layout. A component must look right in any slot it lands in, not only at a given screen width.
- Mark the slot with `container-type: inline-size` and switch the component with `@container (min-width: 30rem)`.
- Change the order of items only with the source order, never with `order` or `flex-direction: row-reverse`, so keyboard and screen reader order match what the user sees.
- Wrap long words and URLs with `overflow-wrap: anywhere` on user content, and let flex children shrink with `min-width: 0`.
- Put a wide table in a wrapper with `overflow-x: auto`, so only the table scrolls, never the page.

## Handling the viewport

- Include `<meta name="viewport" content="width=device-width, initial-scale=1">`. Never set `maximum-scale` or `user-scalable=no`: blocking zoom fails WCAG.
- Use `100dvh` for full-height screens, never `100vh`, which mobile browsers measure with their toolbars hidden. Use `100svh` when the height must never change while the user scrolls.
- Never let the page scroll horizontally at any width from 320 px up.
- Set `font-size` of inputs to at least `1rem`, so iOS Safari does not zoom in on focus.

## Serving media

- Give every `img` a `width` and `height`, or an `aspect-ratio`, so the page does not jump while images load.
- Serve sizes with `srcset` and `sizes`, and art-directed crops with `picture`. Set `max-width: 100%; height: auto` on images in the base stylesheet.
- Load images below the fold with `loading="lazy"`. Never lazy-load the largest image at the top of the page.
- Use SVG for icons and logos.

## Adapting input

- Decide hover and touch behavior with `@media (hover: hover)` and `@media (pointer: coarse)`, never with the screen width. A wide screen can be a touch screen.
- Never hide an action behind hover alone. Show it, or put it in a menu a tap can open.

## Checking a layout

- Check every page at 320, 375, 768, 1024, 1440 and 1920 px wide, and in landscape on a phone.
- Check at 200% browser zoom and with the browser font size set to 20 px. Nothing may be cut off or overlap.
- Check that no width from 320 px up scrolls horizontally: drag the window across the whole range, not only the breakpoints.
- Check with long text: a long name, a long word and a translated string about 40% longer than the English one.
