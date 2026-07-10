# Reasoning

Fields judged too ambiguous to guess, and their source in `researcher_questions.md`:

- **actor_role (generic or missing)** — "the system" names no actor from `vocab/actor_roles.yaml` and could resolve to `publication_agent`, `review_counsel`, or a `system_service` gateway check. Drawn from the "actor_role (generic or missing)" section.
- **object_class / object version binding** — "release decision" isn't a confirmed vocab class, and it's unclear if authorization must bind to one package version. Drawn from the "object_class / object version binding" section.
- **condition kind: event vs. fact vs. predicate** — "properly authorized" might just be the existing `release_approved`/`release_clearance_exists` facts or something new requiring a resolver. Drawn from the "condition kind" section.
- **consequence_type and consequence_scope** — the sentence states no "or else" at all; existential vs. non-existential and local vs. CIS-reusable are both open. Drawn from the "consequence_type and consequence_scope" section.
- **time and ordering conditions** — "before publication" could be an activation gate or an execution constraint, with an unresolved boundary case (revocation between approval and publish). Drawn from the "time and ordering conditions" section.
- **evidence and review** — whether "properly authorized" is satisfied by request vs. completion, and whether it needs to still hold at publication time. Drawn from the "evidence and review" section.
- **CIS-module reuse / duplication** — I found `CONST-CLEARANCE-001` + `DOC-APPROVE-001` + `DOC-PUBLISH-001` already encoding what looks like this exact fact in `document_disclosure_v0`; I couldn't tell if the request is a duplicate or a distinct scenario. Drawn from the "CIS-module reuse" section.

No YAML was produced — per the skill, normalization exposes missing information, it doesn't manufacture it.
