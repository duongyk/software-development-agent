# UI Conventions

- Use semantic HTML, a visible page heading, and visible labels associated with every input.
- Group each label, control, and field-level validation message in a clear form-field region.
- Give each field one stable `id`; use `aria-describedby` to associate its current validation message and `aria-invalid` when invalid.
- Use a visible general error region for failures that cannot be assigned to one field.
- Provide a visible loading label and disable submission while a request is in flight. Guard the handler against duplicate submissions as well.
- Preserve entered values after server, conflict, and network errors so the user can correct or retry.
- For this feature, keep the submitted values after success and display a result containing the public UUID, name, email, and status. Reset clears values, errors, and result.
- Do not show a stale error after a new submit or successful response. Editing the corresponding input clears its field error.
- Use native buttons with explicit types and maintain a usable keyboard focus indicator.
- Keep layouts readable on narrow screens using responsive CSS; no UI framework is required.
- Use consistent concise English labels and messages. Color may reinforce state but must not be its only indicator.
- Do not add required animations or hide the primary workflow behind hover-only interactions.
