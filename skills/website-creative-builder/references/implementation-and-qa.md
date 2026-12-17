# Implementation and Visual QA

## Implementation principles

- Read the existing project instructions and inspect its structure before editing.
- Preserve established naming, linting, formatting, routing, and testing conventions.
- Implement in vertical slices that can be run and reviewed.
- Keep content, components, and design tokens organized.
- Prefer accessible native controls over custom interaction when possible.
- Ensure all controls have visible focus states and keyboard behavior.
- Use responsive images and avoid shipping oversized assets.
- Split or lazy-load expensive 3D code; show a meaningful poster/fallback while loading.
- Dispose of Three.js geometries, materials, textures, renderers, and event listeners when appropriate.
- Cap device pixel ratio for expensive WebGL scenes and consider low-power/mobile devices.
- Respect `prefers-reduced-motion` and avoid scroll-jacking.

## Browser QA checklist

Run the actual app and inspect at representative viewport widths, such as:
- Mobile: 390 × 844
- Tablet: 768 × 1024
- Desktop: 1440 × 900

Adjust sizes to the target audience and project.

Check:
- Header, navigation, hero, content sections, footer
- No horizontal overflow
- Text wrapping and readable line lengths
- Images, video, and 3D scene loading
- Hover, focus, active, disabled, and error states
- Forms and validation
- Links and route transitions
- Keyboard-only navigation
- Reduced-motion mode
- Console and network errors

## Visual regression loop

1. Capture screenshots at the selected viewports.
2. Compare with the approved design proposal.
3. Identify the highest-impact visual mismatch.
4. Fix it.
5. Capture again.
6. Repeat until the main differences are resolved or a limitation is documented.

Do not claim pixel-perfect matching unless a defined comparison was performed. Do not hide defects by changing the approved design without asking the user.


## Browser tool selection

Follow `browser-strategy.md`. Reuse the active agent's native browser integration first (Claude in Chrome for Claude Code), then an existing Browser MCP/agent, then Playwright. Discover actual capabilities instead of assuming tool names or installing a new stack. Report the browser actually used.
