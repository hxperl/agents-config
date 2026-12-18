---
name: flash-worker-orchestration
description: >-
  Compatibility entry for requests naming the former Flash worker workflow.
  Follow parallel-worker-orchestration for current models, scoped delegation,
  quota checks and worker lifecycle management.
---

# Legacy worker workflow entry

This name is kept for existing references; it does not select a Flash model.
Read and follow [parallel-worker-orchestration](../parallel-worker-orchestration/SKILL.md)
before dispatch. That skill and its references own provider routing and lifecycle
instructions; do not maintain a second model table here.

Use the current `agy models` list and the matching quota group. Bounded fact
work uses Hydrogen Low where permitted; small supplied-context language work
can use AGY Sonnet Low/Medium. Important judgments follow the main skill's
Claude/Codex and Carbon review rules. A model's presence does not prove quota
availability or task suitability.

This entry does not authorize additional workers, tickets, external writes or
provider substitutions. Preserve the user's requested scope and provider, the
OpenCode ban and project data restrictions in the main skill.
