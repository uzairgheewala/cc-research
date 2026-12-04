"""DLV-06/11: bounded passive audit procedures, not a general explanation agent."""

def assess(case, *, method="candidate"):
    from .contract import Packet
    packet = Packet(case)
    if method == "candidate":
        from .profiles import run
    elif method == "comparator":
        from .comparator import run
    else:
        raise ValueError("unknown audit method")
    return run(packet)
