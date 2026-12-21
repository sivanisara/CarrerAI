---
name: careerai-design
description: Design system for the CareerAI application. Use this whenever you create or change any HTML, CSS, JavaScript UI or page layout in static/.
---

# CareerAI Design System

## Colours
- Ink: `--ink` for main text.
- Muted: `--muted` for hints and secondary text.
- Paper: `--paper` for the page background.
- Surface: `--surface` for cards and input fields.
- Brand: `--brand` for the header and primary buttons.
- Accent: `--accent` for focus outlines and active navigation.
- Error: `--error` for validation messages.

Use the CSS variables defined in `static/styles.css`. Do not introduce random colours.

## Typography and Spacing
- Use the system font stack defined in `--font`.
- Main heading: 1.75rem.
- Body text: 1rem.
- Hint text: 0.9rem.
- Use the spacing scale: 4px, 8px, 16px, 24px and 40px.

## Components
- Use one primary button for the main action on each screen.
- Every form field must have a visible label.
- Place hint text below the relevant field.
- Show validation errors only after the user interacts with the field.
- Use native HTML dialog elements for confirmation and review.
- Use `role="status"` for important success and status messages.

## Layout
- Keep the main content width at a maximum of 720px.
- Keep paragraphs left-aligned.
- Maintain consistent spacing between sections.
- Ensure the layout works on desktop and mobile screens.

## Banned Design Patterns
- Purple or blue gradients.
- Glassmorphism and glowing shadows.
- Emoji used as icons.
- Repeated cards with identical layouts.
- Generic slogans and unnecessary hero sections.
- Everything centred without a clear reason.

## Accessibility
- Maintain at least 4.5:1 text contrast.
- All interactive elements must work with keyboard navigation.
- Always provide visible focus indicators.
- Use semantic HTML elements.
- Provide meaningful labels for form fields.
- Respect reduced-motion preferences.