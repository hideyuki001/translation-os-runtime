# AGENTS.md

## Repository purpose

This repository currently represents engineering evidence and development status for Translation OS Runtime.

It is not yet the complete implementation repository.

## Mandatory repository rules

Future automated or agentic work must:

1. preserve frozen release identities and evidence provenance;
2. distinguish implementation PASS from independent audit PASS and Formal Closure;
3. never silently modify frozen Stage 4B material;
4. never weaken, skip, delete, or reinterpret tests/audit gates merely to obtain PASS;
5. preserve fail-closed semantics and explicit uncertainty;
6. keep evidence/documentation changes separate from implementation changes;
7. report any conflict between requested work and frozen authority;
8. never claim certification, production readiness, or Formal Closure without explicit authoritative evidence;
9. keep `STV-CLOSURE-AUTH-001` visible until a later authoritative audit closes it;
10. treat the Independent Closure Report as the current authority for Closure status.

## Code Review Rules

When full implementation source is later added, review consequential risks first:

- authority-root substitution;
- caller-controlled verification authority;
- replay authority drift;
- modified-but-valid Schema substitution;
- frozen baseline mutation;
- fail-open behavior;
- weakened validation or test expectations;
- provenance loss;
- bypassable review/Kernel gates;
- unsupported completion or certification claims.

Formatting and stylistic issues are secondary to these boundaries.
