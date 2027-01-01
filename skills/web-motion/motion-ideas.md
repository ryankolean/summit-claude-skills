# Motion ideas

Use when the user asks "how could this site move", "give me animation ideas", or a site feels static.

## Output: a motion plan

Return a table, one row per moment, then a short build order. Ground each row in the actual page
(read the routes and sections first).

| Section | Moment | Effect | Tool | Cost | Reduced-motion fallback |
|---|---|---|---|---|---|
| Hero | Headline on load | Words rise and unblur, 0.06s stagger | React Bits `SplitText` (gsap) | +gsap | Static text |

Rules for the plan:

- **One signature moment** (usually the hero or one pinned story section). Everything else supports it.
- **2 to 4 supporting patterns** reused across sections (same ease, same distance, same stagger) so the
  site feels designed, not decorated.
- **Micro interactions on controls** (buttons, nav, forms): short, under 300ms.
- **Name the engine budget**: gsap only, gsap + motion, or + three/ogl. Fewer is better.
- Offer 2 or 3 directions when the brand is unclear (calm/editorial, bold/kinetic, playful/tactile).

## Idea menu by section

| Section | Ideas | Tool |
|---|---|---|
| Whole site | Smooth scroll with anchor offsets | Lenis |
| Whole site | Page transitions (fade/clip wipe between routes) | GSAP timeline, or View Transitions API |
| Whole site | Film grain or subtle noise overlay | React Bits `Noise` |
| Hero | Split headline reveal (chars, words or lines) | GSAP SplitText, React Bits `SplitText`/`BlurText` |
| Hero | Rotating phrase ("Lunch. Dinner. Late night.") | React Bits `RotatingText`, `TextType` |
| Hero | Ambient animated background | React Bits Backgrounds (`Aurora`, `Silk`, `Grainient`, `DarkVeil`) |
| Hero | Image scales down from full bleed into the layout on scroll | GSAP ScrollTrigger `scrub` |
| Hero | Scroll cue that fades as you leave | ScrollTrigger |
| Hero | Paper-cutout collage: layers land with a small rotation and a stop-motion step | GSAP `steps()` ease, ScrollTrigger `scrub` per layer |
| Hero | Kinetic type: oversized phrase in short beats, words slide, stretch or snap | GSAP SplitText + timeline |
| Story / about | Pinned section, content steps through as you scroll | ScrollTrigger `pin` + timeline `scrub` |
| Story / about | Text that brightens word by word as you read | React Bits `ScrollReveal`, GSAP SplitText + scrub |
| Story / about | Horizontal scroll gallery inside vertical page | ScrollTrigger pin + x tween |
| Story / about | Parallax layers at different speeds | ScrollTrigger `scrub`, or Lenis velocity |
| Story / about | Blueprint reveal: grid, thin outlines draw, dimension lines and labels, one scan pass | GSAP DrawSVG + timeline |
| Features / menu | Cards stagger in on enter | ScrollTrigger.batch, React Bits `AnimatedContent` |
| Features / menu | Cards stack and pin as you scroll | React Bits `ScrollStack` |
| Features / menu | Spotlight or tilt on hover | React Bits `SpotlightCard`, `TiltedCard` |
| Features / menu | Filter / reorder with smooth layout change | GSAP Flip |
| Stats | Numbers count up when visible | React Bits `CountUp`, GSAP snap tween |
| Logos / press | Infinite marquee, pauses on hover | React Bits `LogoLoop` |
| Logos / press | Marquee speed tied to scroll velocity | React Bits `ScrollVelocity`, Lenis `velocity` |
| Gallery | Drag/throw carousel | GSAP Draggable + Inertia, React Bits `CircularGallery` |
| Gallery | Image trail following cursor | React Bits `ImageTrail` |
| Illustration / logo | Line drawing on scroll | GSAP DrawSVG |
| Illustration / logo | Shape morph between states | GSAP MorphSVG |
| Illustration / logo | Object follows a path as you scroll | GSAP MotionPath + ScrollTrigger |
| Illustration / logo | Liquid morph: glossy blob stretches, merges, settles, loops | GSAP MorphSVG, React Bits `MetaBalls` (WebGL) |
| Location / map | Route draws between places, marker rides it, labels appear on arrival, slow zoom to the destination | GSAP DrawSVG + MotionPath |
| CTA | Magnetic button | React Bits `Magnet`, GSAP quickTo |
| CTA | Opposing marquee rows of one repeated phrase | GSAP `xPercent` loop, React Bits `ScrollVelocity` (+motion) |
| CTA | Border light travelling the outline | React Bits `StarBorder` |
| CTA | Spark burst on click | React Bits `ClickSpark` |
| Nav | Header hides on scroll down, shows on up | ScrollTrigger `onUpdate` direction, Lenis `direction` |
| Nav | Pill indicator slides between links | React Bits `PillNav`, GSAP Flip |
| Nav | Full-screen menu with staggered links | React Bits `StaggeredMenu`, GSAP timeline |
| Footer | Oversized wordmark that reveals as you reach the end | ScrollTrigger scrub on clip-path |
| Forms | Field focus, success check draws in | GSAP DrawSVG, React Bits Micro (`SpringCheck`) |

## Control menu

Ten ready-made control transitions from the summit-components motion library.

- Offer at most three for one site, chosen from controls the page already has. Never add a control
  just to show a transition.
- List the ones that fit in the motion plan, and let the person choosing pick by name.
- Copy the matching `data-option` block from the file, then restyle it with the site's own
  `--summit-*` tokens.

Files are in `summit-components/motion/examples/`.

| Option | What the visitor sees | Good for | Not for | File |
|---|---|---|---|---|
| `magnetic-button` | Button leans a few pixels toward the mouse | The one main button on a page | Phones (it does nothing there) or several buttons | `06-micro-interactions.html` |
| `tab-pill` | Highlight slides to the chosen tab | Menus, price lists, hours | More than five choices | `09-practical-controls.html` |
| `corner-menu` | Menu grows from its button's corner | Account areas and tools | A site's main navigation | `09-practical-controls.html` |
| `search-expand` | Icon opens into a search field | Shops and sites with many articles | Sites with no real search, or where search is the main task | `09-practical-controls.html` |
| `button-progress` | Button becomes its own progress bar | Uploads and long tasks with real progress | A contact form, which shows "Sending" and then the result | `09-practical-controls.html` |
| `skeleton-handoff` | Grey placeholders fade into real content | Live stock, bookings and search results | Content already in the built page | `09-practical-controls.html` |
| `toggle-squash` | Switch knob stretches as it slides | Settings that apply at once | A choice sent with a form | `10-accent-controls.html` |
| `liquid-heart` | Heart fills with moving liquid | Saves and favorites on playful brands | Formal brands, or more than one style per site | `10-accent-controls.html` |
| `velocity-tilt` | Slider's value bubble leans as it moves | Price filters and quote calculators | Pages with no slider | `10-accent-controls.html` |
| `hold-to-confirm` | Hold to finish a delete | Signed-in tools and admin screens | Public client pages | `10-accent-controls.html` |

## Self-contained SVG scenes

Route map, paper cutout, blueprint, kinetic type and liquid morph each work as inline SVG (or stacked
images) plus one GSAP timeline, no video file. Text stays real, colors stay themeable, the page stays
light. Seen in https://www.instagram.com/p/De7J3kdANwB/ as Claude-generated HTML/SVG loops.

| Scene | Build | Watch for |
|---|---|---|
| Route map | Arc `path` revealed with `drawSVG`, marker on the same path via `motionPath` with matching duration and ease, labels fade in at matching progress, then scale the group a little toward the destination | Trace outlines from real geodata or label it a stylized diagram. Interactive maps belong in MapLibre |
| Paper cutout | 3 to 5 transparent PNG/WebP layers, irregular edges, limited palette, entrances on `ease: 'steps(6)'` with 2 to 5 degrees of rotation, slow drift at a different speed per layer | Bake shadows into the images; animating `filter: drop-shadow` repaints every frame |
| Blueprint | Dark blue grid, parts drawn in a set order with `drawSVG`, then dimension lines, then labels (React Bits `TextType`, or a `clip-path` wipe), then one scan line on `y` | Measurements are real or marked illustrative |
| Kinetic type | `SplitText` into words, one beat per word group, one accent color on the key word, hold the full phrase long enough to read | Use the client's exact copy. One real text node; repeated marquee rows get `aria-hidden` |
| Liquid morph | One `path` with `morphSVG` through blob shapes, `repeat: -1`, `yoyo: true`, `power2.inOut`; gloss from an SVG `radialGradient`. `MetaBalls` or `MetallicPaint` when it should react to the cursor | Those two are WebGL and use the page's one slot. Never invent a client logo; ask for the SVG |

Every scene:

- Author the finished composition as the default markup and animate with `gsap.from`. No JS and
  reduced motion then both show the final frame, never a blank one.
- Text, colors and durations sit in CSS variables or one config object at the top.
- A loop that runs past 5 seconds needs a visible pause control (WCAG 2.2.2).
- Pause offscreen with ScrollTrigger `toggleActions: 'play pause resume pause'`.

## Choreography defaults

- Ease: `power3.out` or `expo.out` for entrances, `power2.inOut` for scrubbed motion.
- Duration: 0.6 to 0.9s entrances, 0.15 to 0.3s micro interactions.
- Distance: 20 to 40px translate; avoid large slides on mobile.
- Stagger: 0.04 to 0.08s per char/word, 0.08 to 0.12s per card.
- Trigger: `start: 'top 80%'`, play once (`toggleActions: 'play none none none'`) for reveals.
- Scrub: `scrub: 1` (a little lag reads smoother than `true` with Lenis).

## Where to look for more

- GSAP: https://gsap.com/showcase/ (sites), https://gsap.com/demos/ (patterns with code).
- Lenis: https://www.lenis.dev/showcase (sites built on it).
- React Bits: live demos on each component page; Background Studio at https://reactbits.dev/tools.
- Use `website-design-extractor` or the browser to study a reference site's motion before copying the feel.
