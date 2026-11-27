# Passive audit contract v2

Tickets: DLV-06, DLV-08, DLV-09, DLV-10, DLV-11.

This version repairs the observation/warrant distinction exposed in the frozen
v1 finite panel. The v1 implementation, 93/96 key-conformance result, original
keys and reference failures remain unchanged. This is research-sidecar code,
not a Q2 action-admission policy or universal Crucis qualification.

Entry point: `assess_packet(raw, method="candidate"|"comparator")`. Inputs use
`q1.audit_episode_packet/2.0`, `q1.audit_episode_limits/2.0` and observation
`map_version="2.0"`. All v1 field bounds, supplied-byte identity checks and
finite-reference/output grammar remain; `upgrade` explicitly migrates envelope
version fields. New kind `record_warrant` uses `requested_strength="record_support"`.
Application/attribution retain `record_observation`. Outputs identify procedure
`q1.audit_episode_procedure/2.0` and account version2.0.

For application, an explicit bound Boolean receipt supports a narrow statement
about that selected occurrence. Multiple receipts require closed event selection.
A closure alone does not create a missing negative application receipt. Proposals
and endpoint presence/absence do not establish application. Conflicting endpoint
records do not erase the narrower explicit application observation.

For attribution, assertion predicates `applied` and `overridden` are judged only
when their historical values are observed. Unknown history returns unresolved,
not a definite unsupported historical conclusion. Override requires an applied
action, a closed event channel, a later definite final event and a matching
same-cutoff graph target. Missing/partial/conflicting endpoints withhold override.
Private-motive attribution remains unresolved.

For record_warrant, the question is whether the supplied readable record entails
the assertion. A readable proposal-only record does not entail application and
can receive `record_warranted=false`, while historical application remains
unresolved in coverage. Unavailable, malformed or unbound events withhold even
the record-warrant judgment. This predicate must never be relabelled historical
truth. Generic latent-motive assertions are not entailed by this event grammar.

Unaffected v1 profile calculations are reused at their existing scopes. The
candidate and comparator share bounded parsing/record identity but have separate
event and output calculations; matching answers are not independent evidence.

`reference_construction.derive_view` creates a literal artifact-deletion view of
its OWN full episode and seals its parent hash. `verify_view` checks that lineage;
`reference_history_notes` flags endpoint conflicts and eligibility distinctions.
It supplies no fresh answers or keys. Separate qualification must derive keys
independently, retain partial/conflicting cases and record actual exposed scope.
