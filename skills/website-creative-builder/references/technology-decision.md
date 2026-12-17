# Technology Decision Framework

Choose the smallest maintainable stack that satisfies the project requirements.

## Decision factors

Score candidate stacks qualitatively against:
- Existing codebase compatibility
- SEO and rendering requirements
- Content editing/CMS needs
- Interaction complexity
- 3D/graphics requirements
- Performance and bundle size
- Accessibility and browser support
- Hosting/deployment fit
- Developer familiarity
- Long-term maintenance

## Practical guidance

- Prefer semantic HTML, CSS, and modest TypeScript for mostly static experiences.
- Prefer a framework when routing, state, content, or application complexity justifies it.
- Prefer the framework already established in an existing repository unless there is a strong reason to migrate.
- Use CSS transforms, SVG, or canvas for simple visual effects before introducing a 3D engine.
- Use Three.js when a real-time 3D scene, spatial interaction, custom shaders, or WebGL rendering is central to the experience.
- Use React Three Fiber in React projects when component-based scene composition is beneficial.
- Use TresJS in Vue projects when Vue-native declarative 3D composition is beneficial.
- Treat Laravel as a backend/application option, not as a reason to force a particular frontend.
- Avoid adding multiple animation libraries that overlap in capability.

## Recommendation format

Present:
1. Recommended stack
2. Why it fits this project
3. Main trade-offs
4. Important dependencies
5. Deployment implications
6. One viable alternative, if meaningful

Then ask the user to approve the stack. Do not scaffold before approval.
