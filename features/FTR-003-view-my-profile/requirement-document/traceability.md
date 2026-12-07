# Traceability Matrix

| Metadata | Value |
|---|---|
| Feature ID | FTR-003 |
| Feature name | View My Profile |
| Version | 1.0 |
| Status | Design drafted; implementation tasks pending |
| Created date | 2026-12-05 |
| Updated date | 2026-12-05 |

| Requirement ID | Requirement summary | Design reference | Task ID | Backend source | Frontend source | Test cases | Actual result |
|---|---|---|---|---|---|---|---|
| FR-001 | Authenticated USER and ADMIN access `/profile`; anonymous visitors must sign in | Screen specification; Security considerations | Not yet defined | Not yet implemented | Not yet implemented | TC-001, TC-002, TC-004 | NOT EXECUTED |
| FR-002 | Use shared API client and session cookie for `/api/v1/users/me`, without an identity selector | API design; API integration | Not yet defined | Not yet implemented | Not yet implemented | TC-003 | NOT EXECUTED |
| FR-003 | Resolve and return only the authenticated user's public profile fields; return the resolved safe 404 when no profile exists | Backend design overview; API design; Request and response models; Sequence flows | Not yet defined | Not yet implemented | Not yet implemented | TC-001, TC-002, TC-003, TC-010 | NOT EXECUTED |
| FR-004 | Unauthenticated profile API request returns safe HTTP 401 | API design; Validation and error handling | Not yet defined | Not yet implemented | Not yet implemented | TC-005 | NOT EXECUTED |
| FR-005 | Display profile fields read-only in a labeled semantic structure | Screen specification; Component responsibilities; Accessibility design | Not yet defined | Not applicable | Not yet implemented | TC-006 | NOT EXECUTED |
| FR-006 | Expose an accessible loading state | UI states; Accessibility design | Not yet defined | Not applicable | Not yet implemented | TC-006 | NOT EXECUTED |
| FR-007 | Display safe errors and provide user-initiated retry only | UI states; API integration; Validation and error handling | Not yet defined | Not yet implemented | Not yet implemented | TC-007, TC-008 | NOT EXECUTED |
| NFR-001 | Do not expose internal database IDs, entities, passwords, or hashes | Request and response models; Security considerations | Not yet defined | Not yet implemented | Not yet implemented | TC-009 | NOT EXECUTED |
| NFR-002 | Do not expose implementation details or secrets in errors | Validation and error handling; Security considerations | Not yet defined | Not yet implemented | Not yet implemented | TC-005, TC-008 | NOT EXECUTED |
| NFR-003 | Derive profile identity from session, not caller input | API design; Backend design overview; Security considerations | Not yet defined | Not yet implemented | Not yet implemented | TC-003 | NOT EXECUTED |
| A11Y-001 | Provide semantic labels and accessible loading, failure, and retry states | Accessibility design; UI states | Not yet defined | Not applicable | Not yet implemented | TC-006, TC-007 | NOT EXECUTED |
| SEC-001 | Require authentication and return only the principal's profile | Backend design overview; API design; Security considerations | Not yet defined | Not yet implemented | Not applicable | TC-001, TC-003, TC-005 | NOT EXECUTED |
| SEC-002 | Do not render values as HTML or reveal internal IDs or credential material | Security considerations; Request and response models | Not yet defined | Not applicable | Not yet implemented | TC-009 | NOT EXECUTED |

The test-case IDs above are planned references for the later test-plan phase; they are not evidence of executed tests. Design references map to [basic-design.md](../basic-design/basic-design.md). Implementation tasks and source files are not yet in place, and no tests have been executed.
