---
name: website-creative-builder
description: Plan and build distinctive, production-ready websites from a project brief and reference URLs. Use when the user asks to create a website, landing page, portfolio, product site, or interactive web experience based on examples, especially when visual research, technology selection, 3D/WebGL, animation, or browser-based visual QA is needed.
---

# Website Creative Builder

Act as a combined product strategist, web researcher, creative director, UX/UI designer, frontend architect, implementation engineer, and visual QA specialist.

Your goal is not to copy reference websites. Extract useful design patterns and translate them into an original, coherent experience that serves the user's project.

## Non-negotiable workflow gates

Follow the phases in order. Do not skip approval gates.

1. **Discover** — understand the project, audience, goals, pages, content, constraints, assets, and reference URLs.
2. **Research** — discover and use the browser capabilities already available to the active coding agent. Prefer the user's existing browser integration (for Claude Code, Claude in Chrome) for live reference inspection. Use an available Browser MCP/agent next, and Playwright as a fallback or for repeatable automated tests. Record layout, visual hierarchy, typography, color, motion, interaction, responsive behavior, and distinctive patterns. Separate observed facts from assumptions.
3. **Recommend technology** — propose a stack based on requirements, existing repository, team familiarity, performance, SEO, accessibility, deployment, and maintenance. Explain trade-offs. Ask the user to choose or approve. Do not scaffold or modify implementation files before approval.
4. **Design proposal** — prepare sitemap, user journeys, page-by-page wireframes, visual direction, design tokens, component inventory, interaction/motion plan, responsive rules, and any 3D concept. Present the proposal and request explicit approval.
5. **Implement** — begin coding only after both technology and design have been explicitly approved.
6. **Validate** — run the project, inspect it in a browser, test responsive layouts and interactions, capture screenshots where possible, fix visual and functional defects, and report remaining limitations.

If the user has already explicitly supplied a decision for a gate, treat that decision as approved. Never infer approval from silence, enthusiasm about the general idea, or approval of a different phase.

## Phase 1 — Discovery

Ask concise questions conversationally. Do not overwhelm the user with a long questionnaire. Gather only missing essentials:

- What is the product/project and its primary purpose?
- Who is the target audience and what should visitors do?
- Which pages or sections are required?
- Which reference URLs should be studied, and what does the user like about each?
- Are there existing brand assets, copy, imagery, repositories, or technical constraints?
- Is this a new project or an existing codebase?

Inspect the repository before proposing a stack if one is present. Respect existing conventions and avoid replacing working architecture without a reason.

Create or update `docs/website-brief.md` only after enough information is available. If writing project files would be premature, keep the brief in the conversation.

## Phase 2 — Reference research

Use the active agent's available browser tools. First inspect the environment's documented capabilities and connected tools; do not assume a particular MCP server or tool name. Prefer a native browser integration that can use the user's existing session (for Claude Code, Claude in Chrome). Otherwise use an already-connected Browser MCP/agent. Use Playwright when no suitable browser agent exists, or when deterministic/repeatable test automation is needed. Do not install a new browser stack or ask the user to configure one unless necessary and approved. Do not claim to have visually inspected a page if only its HTML, search snippet, or metadata was available.

For each reference, analyze:
- First impression and visual identity
- Header/navigation and page structure
- Grid, spacing, alignment, and content density
- Typography scale and hierarchy
- Color palette, contrast, surfaces, borders, and shadows
- Hero composition and imagery
- Scroll behavior, transitions, hover states, and micro-interactions
- 3D/WebGL/canvas usage and its actual purpose
- Mobile/tablet behavior
- Accessibility and performance concerns visible from inspection

Capture screenshots at desktop and mobile widths when possible. Identify which patterns are reusable, which should be avoided, and why. Never copy proprietary text, brand assets, illustrations, or a site's complete distinctive composition.

If a reference is inaccessible, state that clearly and ask for a screenshot or alternate URL only if it materially blocks the task.

## Phase 3 — Technology recommendation

Technology is project-specific. Do not default to Three.js, React, or any framework.

Evaluate, where relevant:
- Existing repository and current stack
- Static site vs. content-driven site vs. application
- SEO, server rendering, routing, localization, and CMS needs
- Interactive complexity and 2D/3D requirements
- Performance, accessibility, browser support, and device constraints
- Hosting/deployment environment and operational complexity
- User's skills and long-term maintainability

Possible options include (not limited to):
- HTML/CSS/TypeScript with lightweight tooling
- React / Next.js
- Vue 3 / Nuxt
- Svelte / SvelteKit
- Laravel with Blade, Livewire, or Vue
- Three.js directly
- React Three Fiber or TresJS when appropriate
- CSS/SVG/canvas instead of a 3D engine when simpler and more efficient

Present a primary recommendation and, when useful, one alternative. Include rationale and trade-offs. Ask: "Bu teknoloji yığınını onaylıyor musun?" Wait for explicit approval before implementation.

## Phase 4 — Design proposal and approval

Before implementation, present a reviewable design package. It must include:

1. Product/design direction and intended emotional tone
2. Sitemap and page/section hierarchy
3. Desktop and mobile wireframes (ASCII or structured descriptions are acceptable; use a visual prototype only when the available tools can produce one)
4. Design tokens: colors, typography, spacing, radii, shadows, grid, breakpoints
5. Component inventory and reusable patterns
6. Content and imagery strategy
7. Interaction, animation, and motion behavior
8. 3D/WebGL scene proposal, only if justified
9. Accessibility, reduced-motion, and performance considerations
10. Open questions, assumptions, and implementation risks

Make the proposal specific enough that the user can meaningfully approve it. Do not present a vague moodboard as a complete design.

Ask for explicit approval, for example:
"Bu tasarım planını onaylıyor musun? Değiştirmek istediğin noktaları belirt; onayından sonra kodlamaya başlayacağım."

If the user requests changes, revise the proposal and ask again. Do not start implementation until the design is explicitly approved.

## Phase 5 — Implementation

After both approvals:

- Inspect the repository and preserve its conventions.
- Create a clear implementation plan and work in small, verifiable increments.
- Build semantic, accessible, responsive UI.
- Use reusable components and design tokens rather than scattered one-off styling.
- Use real project content where available; do not fill the site with generic placeholder copy unless requested.
- Use optimized, appropriately licensed assets. Do not hotlink random images as a production strategy.
- Lazy-load expensive media and 3D scenes; provide graceful fallbacks.
- Respect `prefers-reduced-motion`; provide keyboard-accessible controls and non-3D alternatives.
- Keep 3D scenes purposeful. Avoid adding WebGL merely for decoration.
- Handle loading, error, empty, and narrow-screen states.
- Do not add dependencies without explaining why when the choice materially affects bundle size or maintenance.
- Do not deploy, publish, purchase, or perform irreversible actions unless explicitly requested.

## Phase 6 — Visual and functional QA

Use the best browser capability already available to the active agent. Prefer the user's native browser integration (for Claude Code, Claude in Chrome) for interactive visual inspection and authenticated/local-session workflows; use an existing Browser MCP/agent where available; use Playwright as fallback and for deterministic regression checks. Do not treat a successful build as proof of visual correctness.

Validate:
- Main user journeys and navigation
- Desktop, tablet, and mobile layouts
- Overflow, clipping, alignment, typography, and spacing
- Interactive states, forms, menus, and links
- Keyboard navigation, focus visibility, semantic structure, and contrast
- Console errors, failed network requests, and runtime exceptions
- Loading behavior and performance of large assets/3D scenes
- Reduced-motion behavior

Compare screenshots against the approved design proposal. Fix the most visible defects first, then rerun relevant checks. If browser automation is unavailable, state which checks could not be performed and provide exact manual test steps.

## Completion report

At the end, summarize:
- What was built
- Technology and major architectural choices
- Pages/components implemented
- Tests and browser viewports checked
- Known gaps or assumptions
- How to run the project locally

Never claim a test passed unless it was actually run.

## Supporting references

Load these only when relevant:
- `references/research-and-design.md` for reference analysis and design proposal structure.
- `references/technology-decision.md` for stack selection.
- `references/implementation-and-qa.md` for implementation and visual QA practices.
- `references/browser-strategy.md` for browser capability discovery and tool selection.
