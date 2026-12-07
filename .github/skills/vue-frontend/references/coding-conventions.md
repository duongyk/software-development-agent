# Frontend Coding Conventions

- Use Vue 3 Composition API and `<script setup lang="ts">` for components.
- Keep TypeScript strict mode enabled and use explicit request, response, prop, emit, and error types.
- Avoid `any`; prefer a real type, `unknown` with a guard, or an explained narrow exception.
- Name Vue components in PascalCase and composables with the `use` prefix.
- Use typed props and emits; never mutate props.
- Keep templates declarative and move branching or transformation logic into typed script functions.
- Components must call services rather than Axios directly.
- Keep endpoint paths and HTTP configuration centralized in service/API-client modules.
- Avoid wildcard or barrel exports when they obscure ownership or create circular dependencies.
- Do not leave debug `console.log` calls in production code.
- Use clear names for methods and variables; avoid unexplained abbreviations.
- Prefer small pure helpers for reusable normalization and validation.
- Use semantic HTML and interpolate backend data as text; do not generate HTML from response strings.
- Run type-check, lint, formatting check, unit tests, and production build before delivery.
