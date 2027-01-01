# Polish

Eight finishing habits to apply while styling a page, each with a recipe to copy. `--fg`, `--bg` and
`--brand` are placeholders: map them to the site's own brand tokens and never hard-code a color.

## 1 One hue for grays

Derive hairlines, muted text and panels from the brand foreground and background with `color-mix()`.
Never put a stock cool gray on a warm page. Text contrast stays at 4.5:1 or better: raise the muted
percentage until it passes on both `--bg` and `--panel`.

```css
:root {
  --hairline: color-mix(in oklab, var(--fg) 14%, var(--bg));
  --muted: color-mix(in oklab, var(--fg) 70%, var(--bg)); /* body-size text: measure 4.5:1 */
  --panel: color-mix(in oklab, var(--fg) 4%, var(--bg));
}
```

## 2 Tinted shadows

On a colored background the shadow is a darker version of that color, not black or gray. At most two
layers. Never animate the shadow itself: put the hover shadow on a pseudo-element and fade its opacity.

```css
.card {
  --shade: color-mix(in oklab, var(--brand) 45%, black); /* --brand = the color behind the card */
  position: relative;
  box-shadow: 0 1px 2px color-mix(in srgb, var(--shade) 30%, transparent);
}
.card::after {
  content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
  box-shadow: 0 12px 24px -8px color-mix(in srgb, var(--shade) 40%, transparent);
  opacity: 0; transition: opacity 200ms ease;
}
.card:hover::after { opacity: 1; }
```

## 3 Eased fades

CSS has no built-in easing for gradients, so a two-stop fade over a photo shows a hard band. Use nine
evenly spaced stops with alpha = max x (1 - (3t^2 - 2t^3)). The recipe is max 0.8; for another max,
scale every percentage by max / 0.8. Measure headline contrast over the lightest part of the photo
the headline covers, not the average.

```css
.hero::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(to top,
    color-mix(in srgb, var(--fg) 80%, transparent) 0%,
    color-mix(in srgb, var(--fg) 76.6%, transparent) 12.5%,
    color-mix(in srgb, var(--fg) 67.5%, transparent) 25%,
    color-mix(in srgb, var(--fg) 54.7%, transparent) 37.5%,
    color-mix(in srgb, var(--fg) 40%, transparent) 50%,
    color-mix(in srgb, var(--fg) 25.3%, transparent) 62.5%,
    color-mix(in srgb, var(--fg) 12.5%, transparent) 75%,
    color-mix(in srgb, var(--fg) 3.4%, transparent) 87.5%,
    transparent 100%);
}
```

## 4 No thin small text

Under 18px, font weight is 400 or more. Thin weights are for large display text only.

```css
body, small, .caption, .meta { font-weight: 400; }
.display { font-size: clamp(2.5rem, 6vw, 5rem); font-weight: 200; } /* thin only at display size */
```

## 5 Buttons on one line

Let the row wrap so a second button drops below before a label breaks. If a label still breaks at
320px, shorten the label. Do not force `white-space: nowrap`: it can push a long label off the screen
when text is enlarged.

```css
.actions { display: flex; flex-wrap: wrap; gap: 0.75rem; }
.actions > * { flex: 0 0 auto; max-width: 100%; }
```

## 6 Full-height sections in svh

Write `min-height: 100vh` and then `min-height: 100svh` as a pair; browsers without `svh` keep the
first line.
Do not use `dvh` for page sections: it resizes while the visitor scrolls and the layout jumps.

```css
.hero {
  min-height: 100vh;
  min-height: 100svh;
}
```

## 7 Few left edges

Text, images and buttons inside one section share at most two left edges. Name the two lines once and
start everything on one of them.

```css
.section {
  display: grid; column-gap: 2rem;
  grid-template-columns: [edge] minmax(0, 5fr) [inset] minmax(0, 7fr) [end];
}
.section > * { grid-column: edge / end; }
.section > .inset { grid-column: inset / end; }
```

## 8 Hanging quote marks

For a pull quote or testimonial, hang the opening mark with a negative `text-indent` of about 0.45em
so the letters, not the mark, sit on the left edge. Tune the value to the typeface.

```css
.pullquote { text-indent: -0.45em; }
@supports (hanging-punctuation: first) { /* extra: hanging-punctuation works only in Safari */
  .pullquote { text-indent: 0; hanging-punctuation: first; } /* an extra, never the only method */
}
```
