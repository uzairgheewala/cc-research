"""DLV-06/11: bounded common grammar and passive supplied-byte associations."""
from hashlib import sha256
import json
import math
import re

FORMAT = {"name": "q1.passive_audit_case", "version": "1.0.0"}
MAX_LINE = 1048576
ID = re.compile(r"[A-Za-z0-9_.-]{1,80}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
STAGES = ("initial", "proposal", "application", "final")
NATIVE_SHA = "78a4bf6746ca0426b3737243dfe462f113f9193cccd981c345b224666e4d678c"


class CaseError(ValueError):
    pass


def exact(value, keys):
    return type(value) is dict and set(value) == set(keys.split())


def pairs(pairs_):
    result = {}
    for key, value in pairs_:
        if key in result:
            raise CaseError("case_json")
        result[key] = value
    return result


def loads(text):
    def constant(_):
        raise CaseError("case_json")
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, TypeError, RecursionError) as error:
        raise CaseError("case_json") from error


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def matrix(value, n):
    return type(value) is list and len(value) == n and all(
        type(row) is list and len(row) == n and all(type(x) is int for x in row) for row in value)


def pointer_tokens(pointer):
    if type(pointer) is not str or len(pointer) > 1024 or (pointer and not pointer.startswith("/")):
        raise CaseError("case_grammar")
    result = []
    for token in pointer.split("/")[1:]:
        if re.search(r"~(?![01])", token):
            raise CaseError("case_grammar")
        result.append(token.replace("~1", "/").replace("~0", "~"))
    return result


def select(value, pointer):
    for token in pointer_tokens(pointer):
        if type(value) is dict:
            value = value[token]
        elif type(value) is list and re.fullmatch(r"0|[1-9][0-9]*", token):
            value = value[int(token)]
        else:
            raise KeyError("selection")
    return value


class Packet:
    def __init__(self, case):
        try:
            self._validate(case)
        except CaseError:
            raise
        except (TypeError, ValueError, OverflowError, RecursionError, KeyError) as error:
            raise CaseError("case_grammar") from error
        self.case = case
        self.binding = case["binding"]
        self.domain = self.binding["domain"]
        self.task = case["task"]
        self.profile = case["profile"]
        self.sources = {s["id"]: s for s in case["sources"]}
        keys = ("native", "truth", "support") if self.profile == "AQ2" else ("source",)
        self.evidence = sorted({self.task[k] for k in keys})
        self.cache = {}

    @staticmethod
    def _validate(case):
        if not exact(case, "format case_id question_id profile binding sources task"):
            raise CaseError("case_grammar")
        if not exact(case["format"], "name version"):
            raise CaseError("case_grammar")
        if case["format"]["name"] != FORMAT["name"]:
            raise CaseError("case_grammar")
        if case["format"]["version"] != FORMAT["version"]:
            raise CaseError("case_version")
        if not all(type(case[k]) is str and ID.fullmatch(case[k]) for k in ("case_id", "question_id")):
            raise CaseError("case_grammar")
        if case["profile"] not in ("AQ1", "AQ2", "AQ3", "AQ4", "AQ5"):
            raise CaseError("case_grammar")
        b = case["binding"]
        if not exact(b, "subject product cutoff domain") or not all(type(b[k]) is str and 0 < len(b[k]) <= 256 for k in ("subject", "product", "cutoff")):
            raise CaseError("case_grammar")
        names = b["domain"]
        if (type(names) is not list or not 1 <= len(names) <= 32 or
                not all(type(n) is str and 0 < len(n) <= 128 for n in names) or len(set(names)) != len(names)):
            raise CaseError("case_grammar")
        sources = case["sources"]
        if type(sources) is not list or not 1 <= len(sources) <= 8:
            raise CaseError("case_grammar")
        ids = []
        for source in sources:
            if not exact(source, "id text expected_sha256 expected_length"):
                raise CaseError("case_grammar")
            if not (type(source["id"]) is str and ID.fullmatch(source["id"]) and
                    type(source["expected_sha256"]) is str and HEX.fullmatch(source["expected_sha256"]) and
                    type(source["expected_length"]) is int and 0 <= source["expected_length"] <= 262144):
                raise CaseError("case_grammar")
            text = source["text"]
            if text is not None and (type(text) is not str or len(text.encode("utf-8")) > 262144):
                raise CaseError("case_grammar")
            ids.append(source["id"])
        if len(set(ids)) != len(ids):
            raise CaseError("case_grammar")
        profile, task = case["profile"], case["task"]
        fields = {"AQ1": "source pointer kind", "AQ2": "native truth support target",
                  "AQ3": "source target", "AQ4": "source target", "AQ5": "source"}
        if not exact(task, fields[profile]):
            raise CaseError("case_grammar")
        refs = ("native", "truth", "support") if profile == "AQ2" else ("source",)
        if any(type(task[k]) is not str or task[k] not in ids for k in refs):
            raise CaseError("case_grammar")
        if "target" in task:
            target = task["target"]
            if type(target) is not list or len(target) != 2 or target[0] == target[1] or any(t not in names for t in target):
                raise CaseError("case_grammar")
        if profile == "AQ1":
            pointer_tokens(task["pointer"])
            if task["kind"] not in ("object", "array", "graph"):
                raise CaseError("case_grammar")
        if len(canonical(case)) > MAX_LINE:
            raise CaseError("case_grammar")

    def read(self, id_):
        if id_ in self.cache:
            return self.cache[id_]
        source = self.sources[id_]
        text = source["text"]
        issue, payload = None, None
        if text is None:
            issue = "source_unavailable"
        else:
            raw = text.encode("utf-8")
            if len(raw) != source["expected_length"] or sha256(raw).hexdigest() != source["expected_sha256"]:
                issue = "source_pin_mismatch"
            else:
                try:
                    body = loads(text)
                    if not exact(body, "subject product cutoff domain payload"):
                        issue = "source_json"
                    elif any(body[k] != self.binding[k] for k in self.binding):
                        issue = "source_binding_mismatch"
                    else:
                        payload = body["payload"]
                except CaseError:
                    issue = "source_json"
        self.cache[id_] = payload, (issue+":"+id_ if issue else None)
        return self.cache[id_]

    def output(self, result=None, *reasons):
        return {"case_id": self.case["case_id"], "question_id": self.case["question_id"],
                "profile": self.profile, "work_state": "held" if result is None else "completed",
                "result": result, "reasons": sorted(set(reasons)), "evidence": self.evidence}


def target_matches(payload, packet):
    return payload.get("target") == packet.task.get("target")


def reference(packet, id_, scope):
    body, issue = packet.read(id_)
    if issue:
        return "unavailable", issue
    if not exact(body, "qualification target predicate value scope"):
        return "unavailable", "profile_payload:"+id_
    if body["target"] != packet.task["target"] or body["predicate"] != "direct_edge" or body["scope"] != scope:
        return "unavailable", "reference_scope:"+id_
    q, value = body["qualification"], body["value"]
    if q == "qualified" and value in ("yes", "no", "indeterminate"):
        return value, None
    if q in ("unknown", "conflicting") and value is None:
        return "unavailable" if q == "unknown" else "conflicting", None
    return "unavailable", "profile_payload:"+id_


def ci_values(vector):
    expected = [(i, j) for i in range(4) for j in range(i+1, 5)]
    if type(vector) is not list or len(vector) != 10:
        raise ValueError("ci_unqualified")
    values = []
    for row, pair in zip(vector, expected):
        if (not exact(row, "left right p_binary64_hex") or type(row["left"]) is not int or
                type(row["right"]) is not int or (row["left"], row["right"]) != pair or type(row["p_binary64_hex"]) is not str):
            raise ValueError("ci_unqualified")
        try:
            value = float.fromhex(row["p_binary64_hex"])
        except (ValueError, OverflowError):
            raise ValueError("ci_unqualified") from None
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("ci_unqualified")
        values.append(value)
    return values
