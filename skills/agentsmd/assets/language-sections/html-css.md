### HTML, CSS, and Web Presentation

- Use semantic HTML and preserve keyboard, focus, label, landmark, and accessible-name behavior.
- Use the repository's design tokens, component system, utility framework, and formatting or lint rules. Do not create a second token or spacing system.
- Keep selectors locally owned. Avoid global overrides, escalating specificity, and `!important` unless a documented external-style boundary requires it.
- Represent responsive behavior with the existing breakpoint and container strategy. Do not fix one viewport by hardcoding another.
- Keep state and behavior in the component or runtime layer. CSS must express presentation, not hidden application state.
- Verify user-visible changes at representative supported sizes with the repository's visual or accessibility harness when static inspection cannot prove the result.
