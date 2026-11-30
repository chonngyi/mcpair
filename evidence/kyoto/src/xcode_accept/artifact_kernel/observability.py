"""Opt-in trial extension for a trusted reader's existing P/S table.

Only the coordinator supplies the required (row, side) pairs and observations.
Never accept a generator's grade as an observation. Historical assess() has its
own frozen coverage and does not call this extension.
"""
from copy import deepcopy

GRADES = {'declared', 'effective_readback', 'small_probe_verified', 'unobservable'}
VERIFIED = {'effective_readback', 'small_probe_verified'}


def with_observability(record, required, observations):
    required = set(required)
    result = deepcopy(record)
    seen = set()
    blocked = []
    for row in result['table']:
        for side_name, side in row['sides'].items():
            key = (row['id'], side_name)
            if key in seen:
                raise ValueError(f'duplicate side {key}')
            seen.add(key)
            grade, source = observations.get(key, ('unobservable', None))
            if grade not in GRADES or (grade != 'unobservable' and not source):
                raise ValueError(f'invalid evidence grade or missing receipt for {key}')
            side['observability'] = grade
            side['observability_source'] = source
            side['required'] = key in required
            if key in required and (grade not in VERIFIED or side.get('confirmed') is not True):
                row['passed'] = False
                blocked.append(key)
    if observations.keys() - seen:
        raise ValueError('evidence has no matching table row')
    blocked.extend(required - seen)
    result['observability_blockers'] = [list(key) for key in sorted(blocked)]
    result['passed'] = bool(record['passed'] and not blocked and all(row['passed'] for row in result['table']))
    return result
