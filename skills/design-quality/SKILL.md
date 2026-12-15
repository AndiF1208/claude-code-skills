---
name: design-quality
description: Choose, create, improve, and verify visual design across websites, apps, brand systems, artwork, games, emails, documents, exports, presentations, motion, and data visualizations. Use when visual hierarchy, identity, interaction, or finish matters. Pure backend and nonvisual edits are outside this scope.
---

# Design Quality

## Choose the approach

1. Read the brief and relevant project rules. Identify who uses the result, where they see it, the one job each surface must do, the formats they need, and the product facts that must survive the change.
2. Start with the actual product, contents, brand assets, and audience. Find a visual cue from the subject that can carry the identity across surfaces. Choose one major expressive idea, then give routine controls, text, and hierarchy a quieter treatment.
3. For substantial design, compare the strongest feasible directions against clarity, distinction, accessibility, fidelity to the content, and maintenance cost. Choose the simplest direction that wins those tests. Use supplied references to understand principles and constraints. Preserve licensing and attributions. Keep the visual work original.
4. Choose tools for output fidelity. Prefer the existing stack and source format when they can deliver the result. Add a tool or dependency only for a specific capability the existing workflow lacks. Keep an editable source when the user needs to revise the work. The user's requested format, project runtime, and publishing permissions govern delivery.

## Establish a shared visual system

- Build the palette around existing brand assets and the combination principles in Sanzo Wada’s [A Dictionary of Color Combinations](https://en.seigensha.com/books/978-4-86152-247-5/). Choose a dominant surface, a contrasting ink, and a selective accent. Adapt their proportions and shades for hierarchy, light and dark themes, and semantic states. Verify the source and plate before naming an exact Wada combination. Describe unverified adaptations as Wada-inspired.
- Use typography, spacing, alignment, density, and rhythm to reveal hierarchy. Choose a characterful display treatment where the content benefits, a readable text treatment, and a utility treatment where dates, codes, or data need one. Choose fonts the target can render and distribute.
- Use structural devices to represent information. A timeline earns its rules and dates, a table earns its columns, and a control earns its label. Keep only the words that explain something, enable an action, or communicate a state.
- For a multi-surface product, share recognizable color, type, terminology, and state cues. Adapt the form to each medium. A checkout, an email, and a printed report have different constraints even when they belong to the same product.

## Design for accessibility

- For web UI, target [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) or the applicable project standard. Measure rendered foreground and background pairs across themes and states. Use at least 4.5:1 for normal text, 3:1 for large text, and 3:1 against adjacent colors for visual information required to identify controls and meaningful graphics. Use labels, shapes, or patterns alongside color for meaning.
- Build with semantic controls, descriptive names, and logical reading order. Preserve visible, unobscured focus, keyboard and touch access, accessible errors and status announcements, and readable layouts at zoom and narrow widths. Test the actual workflows with keyboard and assistive technology as well as an automated scan. Report exactly what was tested.
- Honor `prefers-reduced-motion` in CSS and JavaScript. Keep the same information, actions, and result feedback in a stable layout. Avoid scroll trapping, flashing, and interactions that require hover, a pointer gesture, or precise timing. Provide pause or stop controls where applicable.

## Pick the method by deliverable

| Work | Default approach and decision |
| --- | --- |
| Website or app | Implement with the project's components and runtime. Use browser tooling on the actual rendering. Make the first view express the product's purpose with real content or a representative interaction. Choose a signature effect for a story or interaction, then support it with quieter feedback. Read the [web motion guide](references/web-motion.md) for product-specific feedback on sign-in, search, buttons, errors, and other interaction states, even on a single control. |
| Brand, poster, or still artwork | Develop a concise point of view about composition, material, scale, and rhythm. Let a subject-specific detail give the work its character. Use imagery or a canvas tool when visual expression is the primary job. Preserve required text, delivery sizes, crop safety, and print needs. |
| Images and motion | Prefer available, suitable assets or create new work using the appropriate image or motion tool. Use realistic imagery where it communicates the subject, and drawings where precision or style calls for them. Check sources and rights. Review the intended crop, motion timing, readability, and static fallback. |
| Email | Design for the actual email template, with a robust reading order, visible primary action, and legible fallback without images. Preserve text alternatives and transactional facts. Inspect mobile widths, relevant light/dark behavior, and meaningful message variants with fictional data. |
| Documents, exports, and slides | Choose the native editor for editable work and the actual production renderer for exports. Design from the real contents and their longest realistic examples. Preserve links, reading order, form behavior, data, and print semantics. Inspect the exported artifact in its intended viewer. |
| Data visualizations | Choose a representation suited to the decision. Put units, labels, comparisons, sources, and uncertainty where readers need them. Verify data mappings and scale. Add interaction only when it improves exploration. |
| Games and interactive media | Use the project engine and real interaction states. Make gameplay information legible through motion, input feedback, and changing backgrounds. Observe play and validate representative devices or controls. |

Use the relevant connector or tool procedure when the deliverable calls for it. Figma guidance governs work in a Figma file, PDF procedures govern PDF rendering and form verification, and the browser controls govern capture and interactions. These procedures are conditional and supplement the visual decisions here.

## Verify the result in its medium

1. For a broad redesign, create a coverage inventory before edits. Include all distinct routes, locales, roles, breakpoints, dialogs, after-submit screens, emails, and exports specified by the brief. Bind the evidence to the exact candidate. Keep untouched requirements and untested states visible in the inventory.
2. Render and inspect the actual result. For UI, test keyboard, focus, contrast, long text, compact and wide layouts, loading, empty, error, success, and reduced motion where applicable. For exports, inspect every page, glyphs, wrapping, numbering, links, metadata, and formats. For print, check size, margins, and required font embedding. When a named print or archival profile is required, validate the exported file against that profile. For motion and games, inspect the result during interaction.
3. Use fictional fixtures for sensitive surfaces and test adverse states explicitly. Preserve product logic, billing and authorization boundaries, and source-data integrity. Verify the actual authorized environment separately from simulations.
4. Capture screenshots whenever requested or needed to demonstrate visual verification. For full coverage requests, give every requested view and distinct state its own evidence entry. Fix observed issues and re-render affected surfaces. A screenshot or passing test covers only what it exercised.
5. Apply the project's review and release rules. Preserve reserved and unexecuted states explicitly. Deliver the requested source and exports with verified scope and remaining limitations.
