# Reference Research and Design Proposal

## Reference analysis record

For every URL, record:

- URL and access status
- Inspection method (browser, screenshot, source-only, or metadata-only)
- Page purpose and target audience
- Header/navigation structure
- Hero layout and primary call to action
- Section order and content hierarchy
- Grid, spacing, typography, color, and surface patterns
- Image/video/3D treatment
- Motion and interaction details
- Mobile behavior
- Patterns worth adapting
- Patterns to avoid
- Confidence and unverified assumptions

Keep observations separate from recommendations. Do not claim mobile or interaction behavior unless it was tested.

## Synthesis

After reviewing all references:
1. Identify recurring patterns and outliers.
2. Map each pattern to the user's project goal.
3. Select a coherent visual direction rather than combining every reference indiscriminately.
4. Define original brand expression, composition, copy, and assets.
5. Explain what is inspired by references and what is original.

## Design proposal template

### Creative direction
Describe the visual concept, audience fit, and intended tone.

### Information architecture
List pages, sections, navigation, and primary user journeys.

### Wireframes
Describe desktop and mobile structures separately. Include section order, content width, alignment, and CTA placement.

### Design system
Specify:
- Color tokens with semantic names
- Typography families and scale
- Spacing scale and container widths
- Grid and breakpoints
- Radius, border, elevation, and focus styles
- Icon and imagery direction

### Components
List reusable components, their purpose, and important variants/states.

### Motion and interaction
For each motion, state trigger, duration/intensity, purpose, and reduced-motion fallback.

### 3D / WebGL (if justified)
Specify scene purpose, camera, objects, lighting/material direction, user controls, loading strategy, mobile fallback, and performance budget. If 3D does not materially improve the experience, explicitly recommend not using it.

### Accessibility and performance
Cover keyboard access, contrast, semantic HTML, reduced motion, image optimization, code splitting, lazy loading, and fallback behavior.

### Approval checklist
Ask the user to approve or request revisions to:
- Information architecture
- Visual direction
- Page layouts
- Design tokens
- Motion/interaction
- 3D concept
- Responsive behavior
