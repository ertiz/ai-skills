# Browser Strategy

## Core rule

Do not build or mandate a custom browser automation layer inside this Skill. Reuse the browser capabilities already available to the active AI coding agent and the user's environment.

## Capability discovery

At the beginning of reference research and again before visual QA:

1. Inspect the active agent's documented browser integrations and available tools.
2. Identify whether a native browser extension/integration is connected and usable.
3. Identify any existing Browser MCP or browser agent connection.
4. Check whether Playwright is already installed or available in the project.
5. Select the best existing option. Do not assume tool names, MCP server names, permissions, or availability.

## Preferred order

1. **Native browser integration with the user's browser session.** For Claude Code, prefer Claude in Chrome when installed and connected. It can inspect live pages and interact with the browser using the user's session.
2. **Existing Browser MCP / AI browser agent.** Reuse the connected agent if the native integration is unavailable.
3. **Playwright.** Use as fallback, and for deterministic interaction tests, viewport checks, screenshots, and repeatable regression tests.

This is a preference order, not a hard dependency. If the available tool is unsuitable for a task (for example, cannot reach localhost or cannot capture the required viewport), choose another available capability and explain why.

## Reference-site inspection

- Open the actual URL and inspect the rendered page, not only its source or search metadata.
- Explore navigation, scroll behavior, hover/focus states, menus, modals, forms, and meaningful interactions.
- Inspect desktop and mobile layouts when the browser integration supports viewport changes.
- Record what was actually observed and distinguish it from inference.
- Respect authentication boundaries. Use the user's existing signed-in browser session only through the authorized integration; never request passwords in chat or attempt to bypass access controls.
- Do not submit forms, make purchases, publish content, or trigger irreversible actions on reference sites.

## Local development and visual QA

- Start the development server using the project's normal commands.
- Open the local URL in the selected browser tool.
- Inspect the approved design at representative desktop, tablet, and mobile viewports.
- Exercise navigation, buttons, forms, animations, 3D controls, and key user journeys.
- Capture screenshots when supported and compare them against the approved design.
- Use Playwright when repeatable tests, stable selectors, assertions, or automated screenshot capture are required and available.
- If the browser agent cannot access localhost, use an available local-browser route or Playwright. Do not expose a development server publicly unless the user explicitly approves.
- If no browser capability is available, complete only the checks that can be run, state the limitation, and provide manual verification steps.

## Reporting

Always state which browser capability was actually used and what was verified. Never claim a browser test, visual inspection, screenshot comparison, or interaction check that did not occur.
