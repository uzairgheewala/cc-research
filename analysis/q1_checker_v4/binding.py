"""DLV-06/11: binding to an externally pinned expected source, not authentication.

The expectation must be established independently of the submitted packet.
Rehashing an attacker-selected expectation cannot qualify scientific provenance.
"""
import hashlib
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf8')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def select(value, pointer):
    if not isinstance(pointer, str) or not pointer.startswith('/'):
        raise ValueError('nonempty JSON pointer required')
    for part in pointer[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        if isinstance(value, list):
            if not part.isdecimal() or (len(part) > 1 and part[0] == '0'):
                raise ValueError('array pointer')
            value = value[int(part)]
        else:
            value = value[part]
    return value


def assess_bound(packet, source_bytes, expectation, variable_map, selected_field,
                 method):
    """All expected bindings are caller-supplied pins from a separate trust step."""
    from local_contract import parse
    parse(packet)
    required = {'packet_id', 'profile', 'order', 'target', 'variable_map',
                'source_sha256', 'selected_field', 'packet_sha256'}
    if set(expectation) != required:
        raise ValueError('expectation grammar')
    for key, observed in [('packet_id', packet['id']), ('profile', packet['profile']),
                          ('order', packet['order']), ('target', packet['target']),
                          ('variable_map', variable_map), ('selected_field', selected_field),
                          ('packet_sha256', digest(canonical(packet))),
                          ('source_sha256', digest(source_bytes))]:
        if observed != expectation[key]:
            raise ValueError('binding mismatch: ' + key)
    if (not isinstance(variable_map, dict) or len(variable_map) != 3 or
            set(variable_map.values()) != set(packet['domain'])):
        raise ValueError('bijection to packet domain required')
    try:
        selected = select(json.loads(source_bytes), selected_field)
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        raise ValueError('source selection') from exc
    if canonical(selected) != canonical(packet):
        raise ValueError('selected source does not equal packet')
    return {'binding': 'matched_pins', 'assessment': method(packet)}
