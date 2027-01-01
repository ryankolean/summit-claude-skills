# Look and honesty check

Twelve checks for a client site before the client sees it. They catch two things the SEO and
security checks in step 7 do not: copy that is not true, and the visual habits that make a page
read as machine-built. Dashboards have their own list in **data-ui-refine** (Part C); checks 7 to 11
here use the same wording so the two agree.

Source of the idea: [Hallmark's gates list](https://github.com/nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/gates.md)
(MIT). Summit does not install Hallmark or run its scripts, and nothing here is copied from it.

## How to run

From the site repo root, define the search once (zsh and bash; plain `grep`, no ripgrep needed):

```bash
look() {
  grep -rnE \
    --include='*.html' --include='*.css' --include='*.scss' --include='*.js' --include='*.jsx' \
    --include='*.ts' --include='*.tsx' --include='*.astro' --include='*.vue' --include='*.svelte' \
    --include='*.md' --include='*.mdx' \
    --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=dist --exclude-dir=out \
    --exclude-dir=.next --exclude-dir=.astro \
    "$@" .
}
```

Run all 12 in order. A search hit is a place to look, not a verdict: open the line and judge it.
Browser steps use the preview URL, never production. Report one line per check:

- `pass`: the search printed nothing, or every hit was read and is fine (say which).
- `found`: file and line for each real hit.
- `needs a browser`: the search cannot settle it and no preview was opened.

## Must fix before launch

Any `found` here blocks step 8 Launch. A `needs a browser` line also blocks until someone looks.

### 1. Every number, review, testimonial and client logo comes from the client

```bash
look -i --exclude='*.css' --exclude='*.scss' \
  '[0-9][0-9,.]*[+%]|[0-9]+ ?(years|clients|customers|orders|projects|reviews|stars)|testimonial|review|rating|rated|trusted by|as seen|award'
find . \( -name node_modules -o -name .git \) -prune -o -type f \( -ipath '*logo*' -o -ipath '*client*' -o -ipath '*partner*' -o -ipath '*press*' \) -print
```

Match each claim, quote and logo file to a line in the intake folder
(`~/code/summit-intake/<client>/`) or a message from the client. No match means it was made up:
remove it or get the real one. Placeholder names, round figures and five-star blocks with no source
are the usual finds. Review and rating structured data counts too.

### 2. A form says "sent" only after a real request succeeded

```bash
look -i 'thank|success|submitted|has been sent|message sent|be in touch|onSubmit|addEventListener\(.submit|action='
```

Read each submit handler. The success message must sit behind an awaited response that was checked
(`response.ok` or a status code), with a visible error state on the other branch. A timer, an
optimistic state change or a handler with no request at all is a find. In the browser: DevTools >
Network > set throttling to Offline, submit with test data. The page must show an error, not "sent".

### 3. The full content is visible with JavaScript off

```bash
grep -rnE --include='*.html' 'opacity: ?0[;"]|visibility: ?hidden|display: ?none' <out>
grep -c '<h1' <out>/index.html
```

`<out>` is the build output from step 7. Inline hidden styles on content are a find (step 6 bans
them). Then in the browser: DevTools > Cmd+Shift+P > "Disable JavaScript" > reload. Every heading,
paragraph, image, menu link and form field must still be there and readable. An empty root element
or a blank section is a find.

### 4. Every animation has a reduced-motion fallback, and nothing uses `transition: all`

```bash
look 'transition(-property)?:[[:space:]]*all|transition-all'
look -l '@keyframes|animation(-name)?:|transition:|animate-|gsap|framer-motion|motion/react|lenis'
look -l 'prefers-reduced-motion|motion-reduce:|motion-safe:'
```

The first search must print nothing; name the properties instead. Every file in the second list
needs cover from the third: its own reduced-motion rule, or one shared rule or script guard that
reaches it. In the browser: DevTools > Rendering > "Emulate CSS media feature
prefers-reduced-motion: reduce" > reload and scroll the page. Nothing slides, fades in late or
parallaxes, and no content stays hidden.

### 5. Every control has a visible keyboard focus style

```bash
look 'outline:[[:space:]]*(none|0)|outline-none'
look ':focus-visible|focus-visible:|:focus[^-]|focus:'
```

Each hit in the first search needs a replacement focus style on the same element. In the browser:
click the address bar, then press Tab through the whole page. Every link, button, field, menu toggle
and custom control must show a ring or outline you can see against its background, and the order
must follow the page.

### 6. Headline and main button visible at 1280 x 800, hero not sized in plain `vh`

```bash
look '(height|block-size):[[:space:]]*[0-9.]+vh|h-screen|h-\[[0-9.]+vh\]'
```

Any hit on a hero or first section is a find: use `svh` or `dvh`, or let content set the height.
`100svh`, `100dvh` and `calc()` with them do not match and are fine. In the browser: DevTools device
toolbar > Responsive > 1280 x 800 > reload at the top. The full headline and the main button must be
on screen without scrolling.

## Report only

Ryan decides on these. List what was found and change nothing without a yes. Two or more finds is
worth saying out loud in the report.

### 7. Purple or blue-to-purple gradients, or gradient text

```bash
look -i 'gradient|bg-clip-text|background-clip:[[:space:]]*text|(from|via|to)-(purple|violet|indigo|fuchsia)'
```

Read the colors in each hit. Purple, indigo or violet stops, blue running into purple, and any
gradient clipped to text are finds. A brand color from `brand.json` or a soft shadow gradient is not.

### 8. A small spaced-out ALL CAPS label above every section

```bash
find . \( -name node_modules -o -name .git -o -name dist -o -name out -o -name .next \) -prune -o \
  -type f \( -name '*.css' -o -name '*.scss' -o -name '*.html' -o -name '*.astro' -o -name '*.vue' -o -name '*.svelte' \) -print0 |
  xargs -0 awk '/\{/ { sel = $0; line = FNR; up = 0; ls = 0 }
    /text-transform:[ ]*uppercase/ { up = 1 }
    /letter-spacing:/ { ls = 1 }
    /\}/ { if (up && ls) print FILENAME ":" line ": " sel; up = 0; ls = 0 }'
look 'uppercase[^"`]*tracking-|tracking-[^"`]*uppercase'
```

The first command prints each CSS rule that sets both uppercase and letter-spacing; the second
catches the Tailwind pair in a class list. For each selector or component it names, count where it
is used: `look -i '<name>'`. One label on a badge or a footer is fine. The same label sitting over
the heading of most sections is the find.

### 9. Rows of identical cards with an icon in a colored tile

```bash
look -il 'card|feature|icon'
```

The search only says where to look. In the browser, scan each section: three or more cards in a row
with the same shape, each opening with an icon inside a tinted rounded square, then a short heading
and two lines of text, is the find.

### 10. Text joined with middle dots, or an arrow after every link

```bash
look '·|&middot;|&#183;|→|&rarr;|&#8594;|<Arrow|arrow-right|ChevronRight'
```

Meta lines strung together with dots ("Open daily · Downtown · Since 2019") and an arrow glued to
every link or button are finds. One arrow on the main button is a choice; arrows everywhere are a
habit.

### 11. Generic buttons such as "Learn more" and "Get started"

```bash
look -i 'learn more|get started|read more|explore|find out more|click here'
```

A button should say what happens next ("See the menu", "Book a table"). Hits in link or button text
are finds; hits in body copy are not.

### 12. Buzzwords such as "seamless", "elevate" and "unlock"

```bash
look -i 'seamless|elevate|unlock|leverage|empower|streamline|robust|cutting-edge|game-chang|supercharge|revolutioni|next-level|world-class|delve'
```

Hits in copy a visitor reads are finds; suggest the plain word. Hits in code identifiers or docs are
not.
