# Web motion and interactions

Choose the effect that serves the content or action. For a marketing site, motion can carry the story between sections. In an app, use it to explain the result of an action or where an item moved, especially when a transition might otherwise be disorienting.

| Effect | Use and constraints |
| --- | --- |
| Scroll reveals and staged scenes | Reveal a meaningful group or move through a product story as the reader scrolls. Preserve native scrolling and the document reading order. The content and primary action stay usable if the animation or script fails. |
| Parallax, depth, and scroll-scrubbed media | Use restrained layer movement to show composition, product structure, or sequence. Keep text stable. Use a poster or static sequence for reduced motion, narrow screens, or costly playback. |
| Kinetic and morphing type | Animate a short headline or emphasis while preserving one intact semantic heading. Keep the final wording in the document and readable throughout the interaction. |
| Click, tap, and form feedback | Confirm meaningful actions with progress, a short transition, and a persistent result. For example, a document can visibly move into its evidence slot. The final state follows the actual operation and stays clear in failure, retry, and reduced-motion cases. Preserve focus and announce relevant status changes. |
| Cursor and hover | Use bounded magnetic movement, pointer depth, or hover emphasis on a fine pointer where it helps discovery. Keep the native pointer and the actual hit target stable. Give keyboard and touch users equivalent access and feedback. |
| Interactive 3D and shaders | Reserve 3D or WebGL for an experience where the object or spatial interaction matters. Load it after essential content, keep a static equivalent, and test the fallback with WebGL unavailable. |

## Microinteractions by component

Give frequently used controls a deliberate treatment drawn from the product’s shapes, colors, and tone. Decide what each state communicates before choosing an effect. Focus, a crisp border change, or a clear state label can carry a quiet interaction. Reserve the most expressive response for a meaningful moment in the workflow.

| Surface | Design the interaction |
| --- | --- |
| Search and command palettes | Keep frequent in-context filtering inline. Use a command palette when people need site-wide navigation or actions. Give it a visible trigger and an optional ⌘K/Ctrl+K shortcut. A motion-enabled dialog can enter from about 0.96 scale with a brief fade. Use a translucent dimmer first and add blur if it performs well. Move focus inside, support Escape and return focus on dismiss. Apply combobox semantics only where suggestions require them. Keep filter chips and the active result stable during updates, discard stale responses, and make loading, empty and error states distinct. Use a fixed-size skeleton for a perceivable wait, with optional shimmer only while waiting. |
| Buttons and toggles | Design resting, hover, focus, pressed and disabled states. A measured color shift or a slight scale on the inner surface can communicate a press without moving the hit target. For asynchronous actions, reserve space for progress and keep the label or an accessible status available. Guard against duplicate submissions. A short checkmark can acknowledge confirmed success while a readable result persists. On failure surface the reason and the recovery action. |
| Login and verification | Keep the form and its next action in view. An optional split layout can give the brand room on wide screens, with the form first in reading and focus order on small screens. Keep ambient motion away from text and inputs. Floating labels must remain legible on focus, autofill, and filled fields. Give password managers, paste, and one-time code autofill room to work. Use a small transition to introduce code entry and preserve the return and resend actions. Decoration must never respond to password or code contents. |
| Validation and error pages | Place a specific message near the affected field and associate it programmatically. Retain the entered data where appropriate and keep the correction action visible. A one-shot, low-amplitude nudge can reinforce the error when motion is enabled. On a 404, put the recovery link or search first. Add an interactive illustration only when it fits the product and works with a static fallback. |

### Timing and verification

- Use fast, interruptible feedback for direct actions. Start around 100–180 ms for press and focus feedback and 180–280 ms for a typical reveal, then tune against the rendered interaction. For gesture-driven panels or elements that visibly change position, consider a well-damped spring that continues smoothly from the current position. Use a spring preset or sampled CSS easing when that is enough. Reach for a runtime spring when velocity and interruption matter. Avoid visible bounce around text inputs, errors, or payment confirmation. [Motion spring reference](https://motion.dev/docs/spring)
- Keep visual transitions separate from actual operation state. Handle cancel, retry, rapid repeat input and out-of-order results without waiting for animation callbacks. In reduced motion, remove translation, scale, shake and shimmer while preserving focus and status feedback.
- Exercise the relevant flows during review. Open and dismiss search by keyboard and touch, try rapid queries, submit a form with success and failure fixtures, and check autofill, retry and a slow response. Inspect light and dark states where supported, narrow and zoomed layouts, focus visibility, and reduced motion. Verify dialog and autocomplete behavior against the applicable pattern. [W3C modal dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · [W3C combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/)

## Reference and implementation workflow

1. Inspect a small set of relevant live references. Note the trigger, pacing, layout changes, meaning, and mobile or reduced-motion behavior. Capture frames or a short local recording when timing is hard to judge. Use this evidence to design an original treatment. Verify licenses and attribution for any code or asset reused.
2. Start with the project's stack. Use CSS transitions, keyframes, or the Web Animations API for bounded effects. Consider GSAP for a coordinated timeline the native approach cannot maintain simply, Three.js for justified 3D, and Framer or Webflow when the project already uses that authoring workflow. Inspect licensed source or a minimal sandbox before adding anything to the product.
3. Keep content readable before effects load. Prefer transform and opacity for frequent animation. Defer heavier media or canvases, stop work when offscreen, and check before/after loading, scroll responsiveness, and input delays on representative mobile hardware or throttling. Verify normal, reduced-motion, touch, keyboard, and disabled-script or unavailable-renderer behavior as applicable.

## References

- Visual direction and live examples from [Awwwards](https://www.awwwards.com/websites/), [Siteinspire](https://www.siteinspire.com/), and [Made in Webflow](https://webflow.com/made-in-webflow/visual).
- Inspect demo code and techniques in the [Codrops Creative Hub](https://tympanus.net/codrops/hub/tutorials/), [CodePen](https://codepen.io/), [GSAP Showcase](https://gsap.com/showcase/), and [Three.js examples](https://threejs.org/examples/).
- Verify interaction motion with [W3C guidance on Animation from Interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html).

- Use Mobbin for production patterns, Awwwards and Codrops for expressive motion, and Aceternity UI or Magic UI for component ideas. Consider Rive for interactive vector state machines or Lottie for preauthored vector sequences when the intended interaction justifies the runtime and asset. Check reuse rights, dependency cost, and keyboard and reduced-motion behavior before adoption.
