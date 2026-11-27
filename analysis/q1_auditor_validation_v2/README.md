# Passive audit contract v2.2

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
`q1.audit_episode_procedure/2.2` and account version2.0. The wire is unchanged;
2.1 was an explicit post-qualification semantic clarification, not a retroactive
claim that every original 2.0 reference key was uniquely defined.

Version2.2 addresses fresh manuscript-review finding AUD-01: latent-motive
record-warrant queries now qualify event readability/binding/grammar before a
definite lack-of-entailment result. Missing or malformed event records hold.
Historical motive attribution remains unresolved. This targeted exposed
regression repair is not another fresh panel and does not replace any 2.0
qualification or 2.1 exposed result.

For application, an explicit bound Boolean receipt supports a narrow statement
about that selected occurrence. Multiple explicit application receipts remain
unresolved because the wire has no question-level occurrence selector. A closed
event channel establishes capture completeness; it does not choose the question's
occurrence. The former latest-by-order convention is not silently retained.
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

The implemented retention profile asks whether an independently required target
adjacency survives the declared measured carriers at this cutoff. It currently
accepts a separate qualified finite scientific reference whose every model
requires that adjacency. The measured carrier's own assertion cannot establish
the requirement; neither can a carrier-closure receipt. This is one bounded
supported requirement route, not a claim that every possible retention question
must have a scientific reference. Other requirement roles remain unimplemented.

The original 37-case qualification remains recorded as 34/37 literal matches per
method and 33/36 after the preoutput occurrence-ambiguity exclusion. Its later
reference audit distinguishes 33 unique cases, one occurrence ambiguity, one
state-label ambiguity and two underqualified retention controls. Those two
originals did not exercise preservation/loss logic. Exposed copies with an added
independent requirement may qualify the bounded duties but are not a new blind
panel or a replacement score. On the ambiguous incompatible-assumptions case,
both unresolved and inapplicable with null value/withheld strength preserve the
scientific restraint; the original narrower state key remains historical.
