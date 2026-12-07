# Business Rules

| ID     | Rule                                                                                                                               |
| ------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| BR-001 | An email address is required when creating a user.                                                                                 |
| BR-002 | An email address must satisfy email-format validation after trimming and normalization.                                            |
| BR-003 | Email uniqueness is case-insensitive; persisted email is trimmed and normalized to lowercase using locale-independent rules.       |
| BR-004 | A user's name is required and, after trimming, must contain between 1 and 100 characters.                                          |
| BR-005 | A newly created user has status `ACTIVE`.                                                                                          |
| BR-006 | When the public API uses UUID identifiers, it must not return an internal database ID.                                             |
| BR-007 | API error responses must not disclose stack traces, SQL, internal class names, or other implementation details.                    |
| BR-008 | Database uniqueness constraints must enforce email uniqueness even when concurrent requests bypass an application-level pre-check. |
| BR-009 | Authentication email is trimmed and lowercased with locale-independent rules before account lookup and persistence.                |
| BR-010 | Account roles are exactly `ADMIN` and `USER`; only `ADMIN` can create profiles/accounts.                                           |
| BR-011 | Login passwords are never trimmed; new passwords are 8–72 characters, BCrypt-compatible, and stored only as a BCrypt hash.         |
| BR-012 | FTR-001 creates the profile and authentication account atomically; the response never includes password material.                  |
| BR-013 | Initial ADMIN bootstrap is optional, idempotent, environment-configured, and never overwrites an existing account.                 |
