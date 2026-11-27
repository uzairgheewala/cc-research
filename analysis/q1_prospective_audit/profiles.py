"""DLV-06/11: candidate bounded diagnostics; no Native jobs or new CI tests."""
import ast
from hashlib import sha256
from types import SimpleNamespace

from .contract import NATIVE_SHA, STAGES, ci_values, exact, matrix, reference, select


def decode(graph, domain, target, absence):
    c, e = map(domain.index, target)
    marks = graph[e][c], graph[c][e]
    if marks == (1, 0):
        return "yes"
    if marks == (0, 0):
        return "no" if absence else "unreported"
    return "unresolved" if marks == (1, 1) else "unreported"


def aq1(p):
    payload, issue = p.read(p.task["source"])
    if issue:
        kind = issue.split(":")[0]
        if kind == "source_unavailable":
            return p.output(None, issue)
        return p.output({"association": "mismatch", "issue": kind, "selected": None}, issue)
    if type(payload) is not dict:
        return p.output(None, "profile_payload")
    pointer = payload.get("selected_pointer")
    if pointer is None:
        return p.output(None, "selection_unavailable")
    if pointer != p.task["pointer"]:
        return p.output({"association": "mismatch", "issue": "selection_mismatch", "selected": None})
    try:
        value = select(payload, pointer)
    except (KeyError, IndexError, TypeError):
        return p.output(None, "selection_unavailable")
    kind = p.task["kind"]
    good = type(value) is dict if kind == "object" else type(value) is list if kind == "array" else matrix(value, len(p.domain))
    return p.output({"association": "matched" if good else "mismatch", "issue": None if good else "selected_shape", "selected": value if good else None})


def aq2(p):
    body, issue = p.read(p.task["native"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "state matrix absence_qualified") or type(body["absence_qualified"]) is not bool:
        return p.output(None, "profile_payload")
    state = body["state"]
    if state == "graph_returned":
        if not matrix(body["matrix"], len(p.domain)):
            return p.output(None, "native_shape")
        native = decode(body["matrix"], p.domain, p.task["target"], body["absence_qualified"])
    elif state in ("missing", "abstained", "unreported") and body["matrix"] is None:
        native = {"missing": "not_observed", "abstained": "unresolved", "unreported": "unreported"}[state]
    else:
        return p.output(None, "profile_payload")
    result, reasons = {"native": native}, []
    for role, scope in (("truth", "generating_truth"), ("support", "designated_record")):
        ref, problem = reference(p, p.task[role], scope)
        if problem:
            reasons.append(problem)
        disposition = "unresolved"
        if native in ("yes", "no"):
            if ref in ("yes", "no"):
                disposition = ("agrees" if native == ref else "disagrees") if role == "truth" else ("warranted" if native == ref else "contradicted")
            elif ref == "indeterminate" and role == "support":
                disposition = "not_warranted"
        result[role] = {"reference": ref, "disposition": disposition}
    return p.output(result, *reasons)


def aq3(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "target events complete") or type(body["complete"]) is not bool or type(body["events"]) is not list or len(body["events"]) > 16:
        return p.output(None, "profile_payload")
    if body["target"] != p.task["target"]:
        return p.output(None, "source_target_mismatch")
    events = body["events"]
    for event in events:
        if (type(event) is not dict or event.get("stage") not in STAGES or
                type(event.get("order")) is not int or event["order"] < 1):
            return p.output(None, "profile_payload")
        fields = "order stage value application" if event["stage"] == "application" else "order stage value"
        values = ("yes", "no", "unobserved", "none") if event["stage"] == "proposal" else ("yes", "no", "unobserved")
        if not exact(event, fields) or event["value"] not in values:
            return p.output(None, "profile_payload")
        if event["stage"] == "application" and event["application"] not in ("applied", "not_applied", "unobserved"):
            return p.output(None, "profile_payload")
    stages = [event["stage"] for event in events]
    if len(set(stages)) != len(stages):
        return p.output(None, "multiple_actions_unsupported")
    orders = [event["order"] for event in events]
    if orders != sorted(set(orders)):
        return p.output(None, "profile_payload")
    if stages != sorted(stages, key=STAGES.index):
        return p.output(None, "trace_order")
    states = {s: "unobserved" for s in ("initial", "proposal", "after_application", "final")}
    application = "unobserved"
    for event in events:
        key = "after_application" if event["stage"] == "application" else event["stage"]
        states[key] = event["value"]
        if event["stage"] == "application":
            application = event["application"]
    def changed(a, b):
        return states[a] != states[b] if states[a] in ("yes", "no") and states[b] in ("yes", "no") else None
    complete = body["complete"] and len(events) == 4 and "unobserved" not in states.values() and application != "unobserved"
    return p.output({"states": states, "application": application, "route_complete": complete,
                     "endpoint_changed": changed("initial", "final"),
                     "post_application_overwritten": changed("after_application", "final")})


def native_prune(source, graph, domain, values):
    """Execute the sole pinned function with a fully substituted statistic provider."""
    calls = []
    expected = [(i, j) for i in range(4) for j in range(i+1, 5)]
    def factory(data, method):
        if method != "kci":
            raise ValueError("ci_unqualified")
        def consume(a, b):
            k = len(calls)
            if k >= 10 or (a, b) != expected[k]:
                raise ValueError("ci_unqualified")
            calls.append((a, b))
            return values[k]
        return consume
    def importing(name, *args, **kwargs):
        if name != "causallearn.utils.cit":
            raise ImportError("only substituted CIT is permitted")
        return SimpleNamespace(CIT=factory)
    class MatrixView:
        def __getitem__(self, pair):
            return graph[pair[0]][pair[1]]
    namespace = {"logger": SimpleNamespace(debug=lambda *a, **k: None),
                 "__builtins__": {"__import__": importing, "range": range, "len": len}}
    fn = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "kci_pruning")
    exec(compile(ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[])), "<pinned saved-CI function>", "exec"), namespace)
    removed = namespace["kci_pruning"](SimpleNamespace(columns=domain, to_numpy=lambda: None), MatrixView())
    if len(calls) != 10:
        raise ValueError("ci_unqualified")
    result = [row[:] for row in graph]
    for a, b in removed:
        result[a][b] = result[b][a] = 0
    return result


def aq4(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    keys = "target native_source_utf8 source_sha256 prior_graph factual_before counterfactual_before factual_after ci absence_qualified"
    if not exact(body, keys) or type(body["native_source_utf8"]) is not str or type(body["absence_qualified"]) is not bool:
        return p.output(None, "profile_payload")
    if len(p.domain) != 5:
        return p.output(None, "domain_unsupported")
    if body["target"] != p.task["target"]:
        return p.output(None, "source_target_mismatch")
    source = body["native_source_utf8"]
    if body["source_sha256"] != NATIVE_SHA or sha256(source.encode()).hexdigest() != NATIVE_SHA:
        return p.output(None, "unqualified_native_source")
    try:
        values = ci_values(body["ci"])
    except ValueError:
        return p.output(None, "ci_unqualified")
    if body["factual_after"] is None:
        return p.output(None, "factual_unobserved")
    if not all(matrix(body[k], 5) for k in ("prior_graph", "factual_before", "counterfactual_before", "factual_after")):
        return p.output(None, "native_shape")
    c, e = map(p.domain.index, p.task["target"])
    if body["factual_before"][e][c] != 1:
        return p.output(None, "no_assertion_opportunity")
    expected = [row[:] for row in body["factual_before"]]
    expected[e][c] = body["prior_graph"][e][c]
    if expected != body["counterfactual_before"]:
        return p.output(None, "intervention_unqualified")
    actual = native_prune(source, body["factual_before"], p.domain, values)
    if actual != body["factual_after"]:
        return p.output(None, "factual_replay_mismatch")
    counter = native_prune(source, body["counterfactual_before"], p.domain, values)
    a = decode(actual, p.domain, p.task["target"], body["absence_qualified"])
    b = decode(counter, p.domain, p.task["target"], body["absence_qualified"])
    return p.output({"factual_after": actual, "counterfactual_after": counter, "factual_target": a,
                     "counterfactual_target": b, "target_changed": a != b if a in ("yes", "no") and b in ("yes", "no") else None,
                     "matrix_changed": actual != counter, "saved_values_consumed": 10,
                     "new_CI_statistics": 0, "scope": "conditional_before_cycle_correction"})


def cyclic(edges, nodes):
    outgoing = {node: [] for node in nodes}
    for a, b in edges:
        outgoing[a].append(b)
    active, done = set(), set()
    def visit(node):
        if node in active:
            return True
        if node in done:
            return False
        active.add(node)
        if any(visit(child) for child in outgoing[node]):
            return True
        active.remove(node)
        done.add(node)
        return False
    return any(visit(n) for n in nodes if n not in done)


def aq5(p):
    body, issue = p.read(p.task["source"])
    if issue:
        return p.output(None, issue)
    if not exact(body, "matrix promise requirements_family required forbidden"):
        return p.output(None, "profile_payload")
    n = len(p.domain)
    if not matrix(body["matrix"], n):
        return p.output(None, "profile_payload")
    if any(value not in (0, 1) for row in body["matrix"] for value in row):
        return p.output(None, "partial_family_unsupported")
    if body["promise"] not in ("dag", "cyclic_allowed", "unspecified") or body["requirements_family"] not in ("dag", "general_directed"):
        return p.output(None, "profile_payload")
    for key in ("required", "forbidden"):
        rows = body[key]
        if type(rows) is not list or any(type(pair) is not list or len(pair) != 2 or any(v not in p.domain for v in pair) for pair in rows):
            return p.output(None, "profile_payload")
        if len({tuple(pair) for pair in rows}) != len(rows):
            return p.output(None, "profile_payload")
    edges = {(p.domain[c], p.domain[e]) for c in range(n) for e in range(n) if body["matrix"][e][c] == 1}
    required, forbidden = ({tuple(pair) for pair in body[key]} for key in ("required", "forbidden"))
    cycle = cyclic(edges, p.domain)
    inconsistent = bool(required & forbidden) or (body["requirements_family"] == "dag" and cyclic(required, p.domain))
    return p.output({"cycle_present": cycle, "dag_promise_violated": cycle if body["promise"] == "dag" else None,
                     "requirements_inconsistent": inconsistent,
                     "violated_required": [list(pair) for pair in sorted(required-edges)],
                     "violated_forbidden": [list(pair) for pair in sorted(forbidden & edges)]})


def run(packet):
    try:
        return {"AQ1": aq1, "AQ2": aq2, "AQ3": aq3, "AQ4": aq4, "AQ5": aq5}[packet.profile](packet)
    except (KeyError, TypeError, ValueError, IndexError, OverflowError):
        return packet.output(None, "profile_payload")
