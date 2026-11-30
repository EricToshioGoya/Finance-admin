# Spec: <Feature name>

- **ID prefix:** REQ-<AREA>
- **Status:** Draft | Approved | Implemented
- **Related issues:** #N

## Context

Why this feature exists and which user problem it solves.

## Requirements (EARS)

EARS patterns:

- **Ubiquitous:** The system SHALL <response>.
- **Event-driven:** WHEN <trigger>, the system SHALL <response>.
- **State-driven:** WHILE <state>, the system SHALL <response>.
- **Unwanted behavior:** IF <condition>, THEN the system SHALL <response>.
- **Optional feature:** WHERE <feature is included>, the system SHALL <response>.

| ID           | Requirement                                   |
|--------------|-----------------------------------------------|
| REQ-AREA-001 | WHEN ..., the system SHALL ...                |

## Out of scope

What this spec deliberately does not cover.

## Acceptance tests

| Clause       | Test (file::name)                             |
|--------------|-----------------------------------------------|
| REQ-AREA-001 | `tests/...::test_...`                         |
