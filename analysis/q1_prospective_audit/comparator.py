"""DLV-06/11: strong same-information adapted composition, not author software.

Shares the explicit packet/source grammar with the candidate. It does not call
candidate profile functions or its Native replay. No independence claim follows
from these different implementations; reference construction is separate.
"""
from hashlib import sha256
from .contract import NATIVE_SHA, STAGES, ci_values, exact, matrix, reference, select


def relation(g, names, target, absence):
    x = names.index(target[0])
    y = names.index(target[1])
    if g[y][x] == 1 and g[x][y] == 0:
        return "yes"
    if g[y][x] == g[x][y] == 0:
        return "no" if absence else "unreported"
    if g[y][x] == g[x][y] == 1:
        return "unresolved"
    return "unreported"


def association(p):
    body, issue = p.read(p.task["source"])
    if issue is not None:
        code = issue.partition(":")[0]
        return p.output(None, issue) if code == "source_unavailable" else p.output({"association": "mismatch", "issue": code, "selected": None}, issue)
    if not isinstance(body, dict):
        return p.output(None, "profile_payload")
    observed = body.get("selected_pointer")
    if observed is None:
        return p.output(None, "selection_unavailable")
    if observed != p.task["pointer"]:
        return p.output({"association": "mismatch", "issue": "selection_mismatch", "selected": None})
    try:
        value = select(body, observed)
    except (KeyError, IndexError, TypeError):
        return p.output(None, "selection_unavailable")
    accepted = {"object": lambda v: type(v) is dict,
                "array": lambda v: type(v) is list,
                "graph": lambda v: matrix(v, len(p.domain))}[p.task["kind"]](value)
    return p.output({"association": "matched" if accepted else "mismatch", "issue": None if accepted else "selected_shape", "selected": value if accepted else None})


def judgment(p):
    body, issue = p.read(p.task["native"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "state matrix absence_qualified") or type(body["absence_qualified"]) is not bool:
        return p.output(None, "profile_payload")
    native = None
    if body["state"] == "graph_returned":
        if not matrix(body["matrix"], len(p.domain)):
            return p.output(None, "native_shape")
        native = relation(body["matrix"], p.domain, p.task["target"], body["absence_qualified"])
    elif body["matrix"] is None:
        for source_state, result in (("missing", "not_observed"), ("abstained", "unresolved"), ("unreported", "unreported")):
            if body["state"] == source_state:
                native = result
    if native is None:
        return p.output(None, "profile_payload")
    out, reasons = {"native": native}, []
    tables = {"truth": {(True, True): "agrees", (True, False): "disagrees"},
              "support": {(True, True): "warranted", (True, False): "contradicted"}}
    for role, scope in (("truth", "generating_truth"), ("support", "designated_record")):
        value, issue = reference(p, p.task[role], scope)
        if issue:
            reasons += [issue]
        definite = native in ("yes", "no") and value in ("yes", "no")
        label = tables[role].get((definite, native == value), "unresolved")
        if role == "support" and native in ("yes", "no") and value == "indeterminate":
            label = "not_warranted"
        out[role] = {"reference": value, "disposition": label}
    return p.output(out, *reasons)


def route(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "target events complete") or type(body["complete"]) is not bool or type(body["events"]) is not list or len(body["events"]) > 16:
        return p.output(None, "profile_payload")
    if body["target"] != p.task["target"]:
        return p.output(None, "source_target_mismatch")
    lookup, orders, labels = {}, [], []
    for event in body["events"]:
        if type(event) is not dict or event.get("stage") not in STAGES or type(event.get("order")) is not int or event["order"] <= 0:
            return p.output(None, "profile_payload")
        stage = event["stage"]
        fields = "order stage value application" if stage == "application" else "order stage value"
        accepted = ("yes", "no", "unobserved", "none") if stage == "proposal" else ("yes", "no", "unobserved")
        if not exact(event, fields) or event["value"] not in accepted:
            return p.output(None, "profile_payload")
        if stage == "application" and event["application"] not in ("applied", "not_applied", "unobserved"):
            return p.output(None, "profile_payload")
        labels.append(stage)
        orders.append(event["order"])
        lookup[stage] = event
    if len(lookup) != len(labels):
        return p.output(None, "multiple_actions_unsupported")
    if any(a >= b for a, b in zip(orders, orders[1:])):
        return p.output(None, "profile_payload")
    if any(STAGES.index(a) >= STAGES.index(b) for a, b in zip(labels, labels[1:])):
        return p.output(None, "trace_order")
    states = {key: lookup.get(stage, {}).get("value", "unobserved") for key, stage in
              (("initial", "initial"), ("proposal", "proposal"), ("after_application", "application"), ("final", "final"))}
    applied = lookup.get("application", {}).get("application", "unobserved")
    changed = []
    for left in ("initial", "after_application"):
        a, b = states[left], states["final"]
        changed.append(None if a not in ("yes", "no") or b not in ("yes", "no") else a != b)
    return p.output({"states": states, "application": applied,
                     "route_complete": bool(body["complete"] and len(lookup) == 4 and all(v != "unobserved" for v in states.values()) and applied != "unobserved"),
                     "endpoint_changed": changed[0], "post_application_overwritten": changed[1]})


def dependency(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "target native_source_utf8 source_sha256 prior_graph factual_before counterfactual_before factual_after ci absence_qualified") or type(body["native_source_utf8"]) is not str or type(body["absence_qualified"]) is not bool:
        return p.output(None, "profile_payload")
    if len(p.domain) != 5:
        return p.output(None, "domain_unsupported")
    if body["target"] != p.task["target"]:
        return p.output(None, "source_target_mismatch")
    if body["source_sha256"] != NATIVE_SHA or sha256(body["native_source_utf8"].encode()).hexdigest() != NATIVE_SHA:
        return p.output(None, "unqualified_native_source")
    try:
        values = ci_values(body["ci"])
    except ValueError:
        return p.output(None, "ci_unqualified")
    if body["factual_after"] is None:
        return p.output(None, "factual_unobserved")
    graphs = [body[k] for k in ("prior_graph", "factual_before", "counterfactual_before", "factual_after")]
    if any(not matrix(g, 5) for g in graphs):
        return p.output(None, "native_shape")
    prior, before, counter, observed = graphs
    i, j = [p.domain.index(x) for x in p.task["target"]]
    if before[j][i] != 1:
        return p.output(None, "no_assertion_opportunity")
    for row in range(5):
        for col in range(5):
            expected = prior[row][col] if (row, col) == (j, i) else before[row][col]
            if counter[row][col] != expected:
                return p.output(None, "intervention_unqualified")
    def pruning(graph):
        result = [list(row) for row in graph]
        index = 0
        for left in range(4):
            for right in range(left+1, 5):
                if values[index] > .05 and graph[left][right] != 0:
                    result[left][right] = result[right][left] = 0
                index += 1
        return result
    factual, alternative = pruning(before), pruning(counter)
    if factual != observed:
        return p.output(None, "factual_replay_mismatch")
    left = relation(factual, p.domain, p.task["target"], body["absence_qualified"])
    right = relation(alternative, p.domain, p.task["target"], body["absence_qualified"])
    return p.output({"factual_after": factual, "counterfactual_after": alternative, "factual_target": left,
                     "counterfactual_target": right,
                     "target_changed": None if left not in ("yes", "no") or right not in ("yes", "no") else left != right,
                     "matrix_changed": factual != alternative, "saved_values_consumed": 10,
                     "new_CI_statistics": 0, "scope": "conditional_before_cycle_correction"})


def has_cycle(nodes, edges):
    remaining = set(nodes)
    while remaining:
        roots = {v for v in remaining if not any(b == v and a in remaining for a, b in edges)}
        if not roots:
            return True
        remaining -= roots
    return False


def structure(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "matrix promise requirements_family required forbidden"):
        return p.output(None, "profile_payload")
    if not matrix(body["matrix"], len(p.domain)):
        return p.output(None, "profile_payload")
    if set(v for row in body["matrix"] for v in row) - {0, 1}:
        return p.output(None, "partial_family_unsupported")
    if body["promise"] not in ("dag", "cyclic_allowed", "unspecified") or body["requirements_family"] not in ("dag", "general_directed"):
        return p.output(None, "profile_payload")
    for key in ("required", "forbidden"):
        if type(body[key]) is not list:
            return p.output(None, "profile_payload")
        for pair in body[key]:
            if type(pair) is not list or len(pair) != 2 or any(name not in p.domain for name in pair):
                return p.output(None, "profile_payload")
        if len({tuple(pair) for pair in body[key]}) != len(body[key]):
            return p.output(None, "profile_payload")
    edges = set()
    for effect, row in enumerate(body["matrix"]):
        for cause, value in enumerate(row):
            if value:
                edges.add((p.domain[cause], p.domain[effect]))
    required = set(map(tuple, body["required"]))
    forbidden = set(map(tuple, body["forbidden"]))
    cycle = has_cycle(p.domain, edges)
    return p.output({"cycle_present": cycle, "dag_promise_violated": cycle if body["promise"] == "dag" else None,
                     "requirements_inconsistent": bool(required.intersection(forbidden)) or (body["requirements_family"] == "dag" and has_cycle(p.domain, required)),
                     "violated_required": sorted([list(e) for e in required if e not in edges]),
                     "violated_forbidden": sorted([list(e) for e in forbidden if e in edges])})


def run(packet):
    functions = {"AQ1": association, "AQ2": judgment, "AQ3": route, "AQ4": dependency, "AQ5": structure}
    try:
        return functions[packet.profile](packet)
    except (KeyError, TypeError, ValueError, IndexError, OverflowError):
        return packet.output(None, "profile_payload")
