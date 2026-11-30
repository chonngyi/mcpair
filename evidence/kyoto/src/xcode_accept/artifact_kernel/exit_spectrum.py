"""Kyoto target-exit spectrum. The predicate consumes observations from trusted readers.

A side supplies its own bound identity, effective values and artifact locators.
Counts are retained as evidence. Only phase space per primary is compared.
"""
import math

from .observability import VERIFIED, with_observability

ANGLES = (60, 90, 120)
RINGS = [[a - 2.5, a + 2.5] for a in ANGLES]
BANDS = [[0.7, 2], [2, 20]]
FACES = ['front', 'side', 'back']
GEOMETRY = {'radius_mm': 24, 'z_mm': [-15, 15]}
CURRENT = 'outward neutron crossing weight'
AXIS = 'incident beam +z'
ENERGY = 'exit kinetic energy in MeV'
GRID = dict(rings_deg=RINGS, bands_MeV=BANDS, azimuth='full', bounds='[low,high)')
NORMALIZATION = 'all completed incident protons, including zero-contribution histories'
REQUIREMENTS = dict(surface=GEOMETRY, crossing=CURRENT, polar_axis=AXIS,
                    energy=ENERGY, grid=GRID, histories=NORMALIZATION, faces=FACES)


def rcc_cm(values):
    """An RCC is the same solid when its two end planes are exchanged."""
    values = tuple(map(float, values))
    x, y, z, dx, dy, dz, radius = values
    if x or y or dx or dy or not dz or radius <= 0 or not all(map(math.isfinite, values)):
        raise ValueError('expected a finite cylinder on the world z axis')
    return dict(radius_mm=10 * radius, z_mm=sorted((10 * z, 10 * (z + dz))))


def observation(value, source, *, grade='effective_readback'):
    return dict(value=value, source=source, grade=grade)


def unavailable(reason, *, conflict=False):
    return dict(value=None, source=None, grade='unobservable',
                issue='conflict' if conflict else 'unverified', detail=str(reason))


def phase_space(sample):
    """Check coverage and denominators independently of the native tally/reducer."""
    n = sample['completed']
    if type(n) is not int or n <= 0:
        raise ValueError('no completed primary ledger')
    actual = {key: row['denominator'] / n for key, row in sample['bins'].items()}
    expected = {f'{a}/{lo:g}-{hi:g}':
                (hi-lo)*2*math.pi*(math.cos(math.radians(left))-math.cos(math.radians(right)))
                for a, (left, right) in zip(ANGLES, RINGS) for lo, hi in BANDS}
    if actual.keys() != expected.keys() or not all(
            math.isclose(actual[k], v, rel_tol=1e-10) for k, v in expected.items()):
        raise ValueError('six denominators must equal N times ring solid angle times energy width')
    return actual


def assess(left, right):
    """Return one prerequisite record for two independent, bound side readbacks."""
    if left['code'] == right['code']:
        raise ValueError('expected distinct programs')
    table, observations, domains = [], {}, {}
    blockers = []
    binding_errors = {}
    for side in (left, right):
        ident = side.get('identity') or {}
        supplied = side.get('supplied_sha256')
        if not ident.get('job') or not ident.get('binary_sha256') or not supplied:
            binding_errors[side['code']] = side.get('error', 'missing input or host receipt')
        elif any(ident.get('input_sha256', {}).get(k) != v for k,v in supplied.items()):
            binding_errors[side['code']] = 'input differs from the bound job receipt'
    for key, expected in REQUIREMENTS.items():
        sides = {}
        for side in (left, right):
            name = side['code']
            declared = side.get('declarations', {}).get(key)
            obs = side['observations'].get(key, unavailable(side.get('error', 'missing ' + key)))
            if name in binding_errors:
                obs = unavailable(binding_errors[name])
            value = obs['value']
            status = obs.get('issue')
            if not status:
                if obs['grade'] not in VERIFIED or not obs['source']:
                    status = 'unverified'
                else:
                    status = 'confirmed' if value == expected else 'conflict'
            # A declaration can reveal a conflict even when a different input's
            # receipt was supplied. It can never establish an effective value.
            if declared and declared['value'] != expected:
                status = 'conflict'
            if key == 'histories' and status == 'confirmed':
                try:
                    domains[name] = phase_space(side['sample'])
                except (KeyError, TypeError, AttributeError) as exc:
                    status = 'unverified'
                    obs = unavailable('incomplete sample or bin denominator: '+str(exc))
                except ValueError as exc:
                    status = 'conflict'
                    obs = dict(obs, detail=str(exc))
            sides[name] = dict(effective=value, confirmed=status == 'confirmed', status=status,
                               declared=declared, detail=obs.get('detail'))
            observations[key, name] = obs['grade'], obs['source']
            if status != 'confirmed':
                blockers.append([name, key, status])
        ok = all(s['confirmed'] for s in sides.values())
        table.append(dict(id=key, required_value=expected, sides=sides, passed=ok))
    result = with_observability(dict(table=table, passed=not blockers), observations.keys(), observations)
    phase_equal = len(domains) == 2 and all(
        math.isclose(value, domains[right['code']][key], rel_tol=1e-10)
        for key, value in domains[left['code']].items())
    if len(domains) == 2 and not phase_equal:
        blockers.append(['pair', 'phase_space_per_primary', 'conflict'])
    aligned = result['passed'] and phase_equal
    result.update(normalization='sum(outward crossing weights) / (all incident protons * energy width in MeV * full ring solid angle in sr)',
                  scope=dict(observable='target-exit spectrum, central values in six bins',
                             evidence='scoring definition with small probes; 90 degree and exact-edge hits untested',
                             measurement='S-B3/measurement outside this scoring comparison'),
                  sides={s['code']: s for s in (left, right)},
                  pair=dict(requirement='same target-exit spectrum per incident proton, sr and MeV',
                            status='confirmed' if aligned else
                            'conflict' if any(b[2]=='conflict' for b in blockers) else 'unverified',
                            blockers=blockers, equal_phase_space_per_primary=phase_equal if len(domains)==2 else None,
                            phase_space_per_primary=domains),
                  passed=aligned)
    return result
