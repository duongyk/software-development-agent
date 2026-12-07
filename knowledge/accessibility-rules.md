# Accessibility Rules

- Use semantic page, section, form, label, input, button, heading, and definition-list elements.
- Every input must have a visible label whose `for` matches the input `id`.
- All actions must work with a keyboard. Preserve visible focus and support normal form submission with Enter.
- Link field errors to inputs with `aria-describedby` and set `aria-invalid="true"` when the field is invalid.
- After failed validation, focus the first invalid input in reading order.
- Announce success through a polite status region and general errors through an assertive alert region.
- Expose loading feedback with a status message and a disabled submit button.
- Do not use color as the only way to distinguish success or error.
- Automated component tests should check label associations, invalid attributes, error relationships, focus behavior, and live-region roles.
- These checks do not constitute a complete WCAG conformance audit. Do not claim full WCAG compliance without a suitable manual and automated audit.
