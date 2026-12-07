# Coding Conventions

- Use Java 21 and UTF-8.
- Use constructor injection; do not use field injection.
- Use explicit imports; wildcard imports are prohibited.
- Do not use empty `catch` blocks or `System.out` for application output.
- Use clear class, method, and variable names that communicate responsibility.
- Keep methods focused and reasonably short; extract cohesive logic rather than mixing HTTP, business, and persistence concerns.
- Prefer immutable request/response DTOs where practical.
- Document public APIs with JavaDoc when their purpose or behavior is not self-evident.
- Normalize external values deliberately and consistently; avoid locale-dependent transformations.
- Handle errors explicitly and preserve unexpected failures rather than returning success-shaped fallbacks.
- Keep formatting consistent with the existing Java and Gradle style.
- Keep backend source, tests, resources, and Gradle configuration under `project/backend/`.
- Keep frontend source, tests, configuration, and npm metadata under `project/frontend/`.
- Frontend code uses Vue 3 Composition API with `<script setup lang="ts">`, strict TypeScript, typed API models, and semantic templates.
- Vue components call a service layer; only the shared API client uses Axios.
- Frontend validation supports user experience but never replaces backend validation.
