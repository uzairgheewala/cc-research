"""DLV-06/11: standard-library local checker CLI; no retrieval or native execution."""
import argparse
import json
from pathlib import Path
import prior_complete
import shared_complete
import reference_complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--method', choices=['prior', 'shared', 'reference'], default='shared')
    args = parser.parse_args()
    methods = {'prior': prior_complete.assess, 'shared': shared_complete.assess,
               'reference': reference_complete.assess}
    packets = json.loads(args.input.read_text(encoding='utf-8-sig'))
    rows = []
    for packet in packets:
        try:
            row = {'id': packet.get('id'), 'output': methods[args.method](packet)}
        except (ValueError, TypeError, KeyError, IndexError) as exc:
            row = {'id': packet.get('id') if isinstance(packet, dict) else None,
                   'rejected': type(exc).__name__, 'reason': str(exc)}
        rows.append(row)
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
