---
name: ui-ux-design
description: >
  Design, implement, and review OwO UI with token-driven Flutter, React, and WPF
  systems, responsive shells, WCAG 2.2 AA, and purposeful motion. Use for visual
  redesigns, component/layout/theme work, accessibility reviews, and existing OwO
  Recorder Signal pages; preserve current behavior unless the user explicitly changes it.
metadata:
  short-description: Design and review OwO interfaces safely
---

# OwO UI/UX design

Use this skill to turn an interface brief or an existing OwO screen into a coherent, accessible, responsive product surface. Its system conventions come from the OwO Flutter `AppThemeData`, Flight web tokens, and related product variants, but it does not define a default brand palette. For the existing OwO Recorder web app, load [recorder-signal-patterns.md](docs/recorder-signal-patterns.md) when the task touches its Signal visual language, user quota pages, or administration screens.

All paths in this skill are relative to the directory containing this `SKILL.md`. Do not force the OwO process onto unrelated products or a purely visual one-off unless the user asks for it.

## Non-negotiable product contract

1. **Preserve behavior by default.** A visual redesign keeps routes, API calls, request bodies, permissions, business rules, submit timing, content order, and existing workflows intact. Inspect handlers and tests before changing markup. If a behavior change is requested, isolate and state it.
2. **Use semantic tokens.** Feature code consumes the project's existing color, spacing, radius, type, shadow, and motion variables. Never introduce a raw color or ad-hoc spacing value in a component when a token exists. When an app has a local token namespace, map the design to it instead of forcing the generic OwO names.
3. **Make states first-class.** Loading, empty, error, success, disabled, partial, and long-content states need an intentional layout and an accurate accessible announcement. Do not invent metrics, fake records, or synthetic operational status to fill empty space.
4. **Avoid duplicate communication.** If several records produce the same user-facing warning, deduplicate it at the presentation boundary. Keep distinct guidance, merge action lists in stable order, and show one heading for the group. Do not hide a genuinely different issue merely because it appears in the same panel.
5. **Keep changes scoped.** Unless explicitly requested, do not modify unrelated pages, global breakpoints, brand colors, shared component APIs, or user changes outside the requested surface.

## Theme color policy

- Reuse an existing product or brand theme when one is defined.
- Do not define, assume, or silently invent a default brand color in this skill.
- If no theme color is established and the user has not specified one, ask which theme color to use and offer blue-and-white as the default recommendation.
- The question may be skipped only when the user has already provided a color direction or the project clearly defines one.
- Keep primary, secondary, accent, surface, text, border, success, warning, and error roles separate, and verify WCAG 2.2 AA contrast in every supported mode.

## Default design direction

- Use whitespace and a responsive grid to make information scannable. Bento groupings are appropriate for independent metrics or actions; do not turn every row into a decorative card.
- Prefer flat bordered surfaces with restrained shadows. Use radii deliberately by hierarchy; keep controls smaller than primary panels.
- Use a strong display/title weight against a quiet readable body weight. Use a mono face for IDs, timestamps, quantities, scores, and other data where alignment matters.
- Keep one accent for the primary action and status emphasis. Semantic success, warning, and danger colors must remain distinct and readable in both themes.
- Use gradients, blur, and glow only when they explain grouping or hierarchy. Dark mode uses a deep tinted surface rather than pure black.

## Workflow

### 1. Reconnaissance

Identify the product, stack, route, shell, component entry point, existing tokens, data contract, interaction handlers, tests, and current responsive rules. Determine whether the stack is Flutter, Web/CSS/Tailwind, WPF, or unknown. Read only the relevant references below. Write down the single job of the page and the information that must remain in its original order.

Classify the change:

- **Quick fix:** one component or a local style/interaction change.
- **Feature:** a new screen, component, or multi-step interaction.
- **System change:** tokens, theme, breakpoints, shared shell, or public component API.

### 2. Plan before styling

Create a small layout model: page header, primary action, summary or filters, main content, and state surfaces. Choose a desktop and mobile arrangement before editing CSS. Decide which information is a metric, a filter, a record, a status, or an irreversible action; the semantic category should determine the component shape.

Resolve the theme color before implementation according to the policy above. For feature and system changes, load `docs/design-process.md`; a quick fix only needs the relevant token and component guidance.

### 3. Implement in layers

1. Apply tokens and page geometry.
2. Establish hierarchy and responsive reflow.
3. Style component states and interaction feedback.
4. Add only the minimum markup needed for accessible names, regions, status messages, and focus behavior.
5. Keep page-specific rules scoped. Shared changes must be justified by more than one consumer.
6. Implement the smallest coherent change; do not rewrite unrelated UI or introduce an abstraction without a concrete need.

### 4. Apply stack-specific guidance

#### Web / CSS / Tailwind

- Use CSS variables or the project's token layer for color, spacing, typography, radius, and motion.
- Use media queries and the existing responsive shell patterns.
- Verify keyboard order, `:focus-visible`, accessible names and roles, and responsive behavior.
- Use `axe-core` or the project's equivalent when available.

#### Flutter

- Use `AppThemeData`, `ThemeData`, `ColorScheme`, and existing theme helpers rather than CSS concepts or raw values.
- Use `MediaQuery`, `LayoutBuilder`, and existing shell widgets for responsive behavior.
- Verify `Semantics`, text scaling, focus traversal, contrast, `flutter analyze`, and relevant widget tests.

#### WPF

- Use existing `ResourceDictionary`, `DynamicResource`, and theme-manager conventions.
- Preserve keyboard navigation, automation properties, high-contrast behavior, and current window chrome behavior.
- Keep product-local brushes and layout resources in their established scope.

### 5. Validate behavior and presentation

Run the smallest meaningful unit tests first, then the project's build and lint checks. Use Playwright or the available browser harness for changed web routes. Check supported light/dark themes, Chinese/English when localization exists, 320/390/768/1024/1440px or the product's agreed widths, no document-level horizontal overflow, and axe WCAG AA checks. Exercise at least one success, failure, empty, loading, long-content, and destructive-confirmation path when those states exist.

Do not claim that a complete test suite passed when it is incomplete, OOM-prone, blocked by pre-existing failures, or not run. Report the exact targeted checks and their limits.

### 6. Report the outcome

State the files changed, design-system and theme decisions, checks run, and any remaining visual, behavioral, or accessibility risks.

## System defaults

The canonical OwO conventions remain in [design-system.md](docs/design-system.md), [layout.md](docs/layout.md), [components.md](docs/components.md), and [assets/tokens.css](assets/tokens.css):

- 8pt spacing; common 8/12/16px radius; 300ms motion with reduced-motion fallback.
- Light/dark/system modes with semantic surface, text, border, focus, and status tokens. The consuming product supplies its brand palette.
- Desktop sidebar 200px/60px collapsed, mobile shell below 650px, and a 56px app bar unless a product-specific shell says otherwise.
- Native controls and table semantics where appropriate; visible `:focus-visible`; one logical `h1`; status updates via `role="status"` or `role="alert"`.
- Modal focus moves inside, stays contained, closes with Escape when safe, and returns to the trigger.

## Reference routing

| Need | Read |
| --- | --- |
| OwO tokens, themes, and product provenance | `docs/design-system.md`, `assets/tokens.css`, `docs/owo-sources.md` |
| Shell and breakpoint decisions | `docs/layout.md` |
| Component recipes | `docs/components.md` |
| WCAG, semantics, and focus | `docs/accessibility.md` |
| Motion | `docs/motion.md` |
| Design process and decision records | `docs/design-process.md` |
| Test and browser QA patterns | `docs/testing.md` |
| OwO Recorder Signal visual language, admin patterns, state deduplication, and validation matrix | `docs/recorder-signal-patterns.md` |

Load only the references that materially affect the current request. The Recorder reference is an implementation overlay, not a replacement for canonical OwO tokens or product-specific requirements.
