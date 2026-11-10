---
name: ui-ux-design
description: >
  Design, implement, and review UI/UX with the OwO token-driven design system (Flutter
  AppThemeData / Flight web CSS vars), WCAG 2.2 AA, responsive shells (sidebar 200/60,
  mobile bottom nav), and motion-on-purpose. Use when designing components or screens,
  writing CSS/Tailwind/Flutter themes, establishing a design system, reviewing a11y or
  theming, or working on OwO apps (dashboard, flight assistant, bahnklar, middleware web,
  ai-studio, exam-trainer, win-deploy). Prefer this for systemized UI/a11y; use a general
  frontend-design skill for one-off visual styling without design-system workflow.
---

# OwO Design System & UX Specification

Token-driven UI distilled from OwO products (Flutter shells + Flight web port + Studio/Exam/WinDeploy variants). WCAG 2.2 AA, flat bordered surfaces, responsive shells, and purposeful motion.

All paths in this skill are relative to the directory containing this `SKILL.md`.

Use this skill when the task explicitly uses the OwO system, modifies an OwO product, or requires systemized UI, responsive shell, theming, or accessibility work. Do not force the OwO process onto unrelated products or a purely visual one-off unless the user asks for it.

## Execution Workflow

1. **Identify the stack and product.** Determine whether the target is Flutter, Web/CSS, Tailwind, or unknown. Identify any existing product theme or brand rules.
2. **Inspect before editing.** Locate the existing tokens, theme definitions, shared shell, component patterns, and relevant tests. Reuse them unless the task requires a system change.
3. **Classify the change.**
   - **Quick fix:** one component or a local style/interaction change.
   - **Feature:** a new screen, component, or multi-step interaction.
   - **System change:** tokens, theme, breakpoints, shared shell, or public component API.
4. **Load only the required references.** Use the table below. Load `docs/design-process.md` for feature and system changes; a quick fix only needs the relevant token and component guidance.
5. **Resolve the theme color.** Preserve an existing product or brand theme. If no theme color is established and the user has not specified one, ask which theme color to use and offer blue-and-white as the default. Do not silently invent a color palette. The question may be skipped only when the user has already provided a color direction or the project clearly defines one.
6. **Implement the smallest coherent change.** Use tokens and existing abstractions. Do not rewrite unrelated UI, change global breakpoints, or replace branding without an explicit reason.
7. **Verify the result.** Run the stack-appropriate checks below, including responsive and accessibility checks for changed UI when the project supports them.
8. **Report the outcome.** State changed files, design decisions, checks run, and any remaining visual or accessibility risks.

## Workflow Overview

| Phase | Load |
|-------|------|
| OwO tokens & theming | `docs/design-system.md` + `assets/tokens.css` |
| Layout shells & breakpoints | `docs/layout.md` |
| Component recipes | `docs/components.md` |
| Accessibility (WCAG 2.2 AA) | `docs/accessibility.md` |
| Motion | `docs/motion.md` |
| Design process | `docs/design-process.md` |
| Testing & QA | `docs/testing.md` |
| Source map | `docs/owo-sources.md` |

Load only what the task needs.

### Reference loading by scope

| Scope | Required references |
|-------|---------------------|
| Quick fix | `docs/design-system.md`, `assets/tokens.css`, relevant section of `docs/components.md` |
| Feature | Quick-fix references + `docs/layout.md`, `docs/accessibility.md`, `docs/motion.md`, `docs/design-process.md` |
| System change | All relevant documents, including `docs/testing.md` and `docs/owo-sources.md` |

## Guardrails

### Always

1. **No accessibility bypass** — visible `:focus-visible`, logical tab order, correct names/roles; zero critical `axe-core` issues on changed UI.
2. **No layout shift on load** — reserve space before late content.
3. **Motion optional** — `prefers-reduced-motion` fallbacks; motion must not break focus or SR announcements.
4. **Tokens only** — no raw hex/spacing/type in components; use the project's existing tokens, `assets/tokens.css`, or Flutter `AppThemeData` helpers.

### OwO defaults (trim only if documented)

5. **Shell breakpoints** — mobile `<650`, desktop `≥1242`; desktop min content ~1000px; sidebar 200/60.
6. **Theme modes** — support system/light/dark when the product requires them. Dark-only tools (Studio/Exam) set `[data-product]` and document the exception.
7. **Surfaces** — flat cards (elevation 0 + 1px border + radius 12).

### Theme color policy

- Do not define or assume a default brand color in this skill.
- Reuse the product's existing brand or theme tokens when they exist.
- If the user does not know which theme color to use, ask explicitly and offer blue-and-white as the default recommendation.
- Keep semantic roles separate from literal colors: primary, secondary, accent, surface, text, border, success, warning, and error.
- Ensure the selected palette meets WCAG 2.2 AA contrast requirements in every supported theme mode.

### Stack-specific guidance

#### Web / CSS / Tailwind

- Use CSS variables or the project's token layer for color, spacing, typography, radius, and motion.
- Use media queries and the existing responsive shell patterns.
- Verify keyboard order, `:focus-visible`, accessible names/roles, and responsive behavior.
- Use `axe-core` or the project's equivalent when available.

#### Flutter

- Use `AppThemeData`, `ThemeData`, `ColorScheme`, and existing theme helpers rather than CSS concepts or raw values.
- Use `MediaQuery`, `LayoutBuilder`, and the existing shell widgets for responsive behavior.
- Verify `Semantics`, text scaling, focus traversal, contrast, and widget tests where applicable.

### Change boundaries

Unless the task explicitly requests it, do not modify unrelated pages, global breakpoints, brand colors, shared component APIs, or user changes outside the requested surface.

## Quick Reference: OwO tokens

```css
/* Surfaces light → dark */
--color-background: #F5F6FA; /* dark #1A1A2E */
--color-surface: #FFFFFF;    /* dark #16213E */
--color-text-primary / --color-text-secondary
--color-border

/* Space / radius / motion */
--space-sm: 8px; --space-md: 16px; --space-lg: 24px; --space-xl: 32px;
--radius-sm: 8px; --radius-md: 12px; --radius-lg: 16px;
--anim-duration: 300ms;

/* Chrome */
--sidebar-expanded: 200px; --sidebar-collapsed: 60px;
--bp-mobile-max: 649px; --bp-desktop-min: 1242px;
```

Product selectors may include `[data-product="studio"|"exam"|"win-deploy"]` where the project already uses them. Full token reference: `assets/tokens.css`.

## Quick Reference: Type

| Role | Size | Notes |
|------|------|-------|
| Display | 32 / 28 / 24 | Noto Sans SC, bold/semibold |
| Headline / AppBar | 20 | Often Microsoft YaHei |
| Body | 16 / 14 | Default UI 14, lh 1.5 |
| Label / caption | 12 / 11 | |
| Mono | JetBrains / Cascadia | Telemetry & code |

## Quick Reference: WCAG 2.2 AA

Keyboard operable · focus visible · order matches reading · name/role/value · contrast 4.5:1 text · images `alt` · one `h1` · `lang` · target size · status messages. Details: `docs/accessibility.md`.

## Verification

- **Web:** run the project's lint and test commands; check desktop and mobile viewports; verify keyboard navigation and visible focus; run `axe-core` when configured.
- **Flutter:** run `flutter analyze` and relevant widget tests; verify `Semantics`, focus traversal, text scaling, and theme contrast.
- If a check cannot be run, say so explicitly and identify the remaining risk. Do not claim a check passed based only on code inspection.

## Quick Reference: Shells

| Viewport | Pattern |
|----------|---------|
| Mobile | AppBar + content + bottom nav (≤5) + optional drawer |
| Desktop | Collapsible sidebar 200/60 + AppBar + content |
| Tools | Sticky topbar + max-width content (Exam/Studio) |

## Additional Resources

- [owo-sources.md](docs/owo-sources.md) — distillation sources & presets
- [design-system.md](docs/design-system.md) — token architecture
- [assets/tokens.css](assets/tokens.css) — copy-ready CSS
- [layout.md](docs/layout.md) · [components.md](docs/components.md) · [motion.md](docs/motion.md)
- [accessibility.md](docs/accessibility.md) · [design-process.md](docs/design-process.md) · [testing.md](docs/testing.md)
