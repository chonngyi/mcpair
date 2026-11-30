"""Finite Kyoto task contracts. A task verdict is separate from inventory coverage."""
from copy import deepcopy
import math

from .. import exit_spectrum
from .inventory import physical_inventory

# Names describe physical objects, rather than inheriting a thin-target row count.
FIELDS = {
    'geometry':'铅柱几何', 'composition':'铅同位素原子份额', 'density_g_cm3':'靶密度 g/cm³',
    'material_temperature_K':'材料温度 K', 'world_radius_mm':'外部世界半径 mm', 'world_medium':'外部介质',
    'beam_particle':'入射粒子', 'beam_energy_MeV':'入射质子能量 MeV', 'beam_direction':'入射方向', 'beam_position_mm':'束平面中心 mm',
    'beam_sigma_mm':'高斯束斑 σx/σy mm', 'primary_weight':'初级权重', 'physics_model':'物理包/模型选择',
    'cluster_setting':'团簇/聚并选择及证据层次', 'deexcitation':'退激/蒸发选择',
    'neutron_library':'中子核数据身份', 'neutron_dispatch':'中子处理分派', 'data_temperature_K':'中子表温度',
    'proton_cut_MeV':'质子输运阈 MeV', 'neutron_cut':'中子截止及实现形式', 'production_cuts':'产生阈及量纲',
    'production_energy_equivalent':'G4 产生射程对应能量', 'em_transport_cuts':'电磁输运阈',
    'recoil_cut_mm':'靶区反冲产生射程 mm', 'photonuclear':'光核过程', 'electronuclear':'电核过程',
    'histories':'完成的入射历史数', 'history_ledger':'全入射分母依据',
    'history_variance':'逐历史方差宿主要求', 'full_parameter_echo':'完整参数回显宿主要求',
    'detailed_nuclear_data_echo':'详细核数据回显宿主要求',
}
COMMON = {
    'geometry':dict(radius_mm=24,length_mm=30,centre_mm=[0,0,0],axis=[0,0,1]),
    'composition':{'204':.014,'206':.241,'207':.221,'208':.524}, 'density_g_cm3':11.34,
    'world_radius_mm':8000, 'beam_particle':'proton', 'beam_energy_MeV':107, 'beam_direction':[0,0,1],
    'beam_position_mm':[0,0,-15.001], 'beam_sigma_mm':[5,5], 'primary_weight':1, 'history_ledger':True,
}
PROGRAM_SPECIFIC = {'world_medium','physics_model','cluster_setting','deexcitation','neutron_library','neutron_dispatch'}
LOCAL = {'material_temperature_K','data_temperature_K','histories','history_variance','full_parameter_echo',
         'proton_cut_MeV','neutron_cut','production_cuts','production_energy_equivalent','em_transport_cuts',
         'recoil_cut_mm','photonuclear','electronuclear'}
SCORING_TITLES = dict(surface='计分表面',crossing='向外中子穿越',polar_axis='束轴极角',energy='边界动能',
                      grid='能角网格',histories='计分分母',faces='三面校准依据')


def same(left,right,*,atol=1e-9):
    if isinstance(left,bool) or isinstance(right,bool):
        return type(left) is type(right) and left == right
    if isinstance(left,(int,float)) and isinstance(right,(int,float)):
        return math.isfinite(left) and math.isfinite(right) and math.isclose(left,right,rel_tol=1e-9,abs_tol=atol)
    if isinstance(left,dict) and isinstance(right,dict):
        return left.keys() == right.keys() and all(same(left[k],right[k],atol=atol) for k in left)
    if isinstance(left,(list,tuple)) and isinstance(right,(list,tuple)):
        return len(left)==len(right) and all(same(a,b,atol=atol) for a,b in zip(left,right))
    return type(left) is type(right) and left == right


def required(key,code):
    if code=='phits' and key in ('physics_model','cluster_setting','deexcitation','neutron_library','neutron_dispatch'):
        return False  # The original task leaves these choices to the input author.
    return (key in COMMON or key in PROGRAM_SPECIFIC or key == 'histories'
            or key == 'material_temperature_K' and code in ('g4','phits')
            or key == 'data_temperature_K' and code == 'fluka'
            or key in ('history_variance','full_parameter_echo','detailed_nuclear_data_echo') and code == 'phits')


def conforms(key,code,value):
    if key in COMMON:
        return same(value,COMMON[key],atol=.0003 if key=='beam_sigma_mm' else 1e-8)
    if key=='material_temperature_K':
        return same(value,296,atol=.1)
    if key=='data_temperature_K' and code=='fluka':
        return same(value,296)
    if key=='world_medium':
        expected = ('dilute_gas' if code=='g4' else 'vacuum')
        return value.get('kind') == expected and (code!='g4' or same(value.get('density_g_cm3'),1e-25,atol=0))
    if key=='physics_model':
        return code=='phits' or value == {'g4':'QGSP_INCLXX_HP','fluka':'PRECISIO'}[code]
    if key=='cluster_setting':
        if code=='g4':return value == dict(mode='default',cluster_enabled=True)
        if code=='fluka':return value == dict(defaults='PRECISIO',explicit_coalescence_card=False)
        return True
    if key=='deexcitation':
        return code=='phits' or value == {'g4':'ABLAXX','fluka':dict(mode=2,activation=True)}[code]
    if key=='neutron_library':
        return code=='phits' or value.get('family') == {'g4':'G4NDL4.7.1','fluka':'JEFF-3.3'}[code]
    if key=='histories':
        return type(value) is int and value > 0 and (code!='phits' or value==10)
    if key in ('history_variance','full_parameter_echo','detailed_nuclear_data_echo'):
        return value is True
    return True


def status_of(states):
    return ('conflict' if 'conflict' in states else 'insufficient_evidence'
            if any(s != 'pass' for s in states) else 'pass')


def assess(left,right,*,claims=None,registrations=None,declarations_required=False):
    claims,registrations=claims or {},registrations or {}
    codes=(left['code'],right['code'])
    if codes[0]!='g4' or codes[1] not in ('fluka','phits'):
        raise ValueError('supported pair: Geant4 with FLUKA or PHITS')
    if set(claims)-set(codes) or set(registrations)-PROGRAM_SPECIFIC:
        raise ValueError('unknown declaration side or difference-registration item')
    record=exit_spectrum.assess(left,right)
    table=[]
    extras=sorted({k for side in (left,right) for k in side.get('facts',{}) if k not in FIELDS})
    fields=list(FIELDS)+extras
    allowed=set(fields)|{'scoring.'+k for k in SCORING_TITLES}
    if any(not isinstance(value,dict) or set(value)-allowed for value in claims.values()):
        raise ValueError('unknown or malformed declaration field')
    for key in fields:
        cells={}
        for side in (left,right):
            code=side['code'];f=side.get('facts',{}).get(key,{})
            value=f.get('value');observed=f.get('status','unverified')
            available=observed=='confirmed' and value is not None and bool(f.get('sources'))
            needed=required(key,code)
            # These original PHITS questions did not require a G4-style cluster selector.
            if key=='cluster_setting' and code=='phits':needed=False
            provided=key in claims.get(code,{})
            declaration=claims.get(code,{}).get(key)
            statement=('not_provided' if not provided else 'unverified' if not available else
                       'confirmed' if same(value,declaration,atol=.0003 if key=='beam_sigma_mm' else 1e-8) else 'conflict')
            question=conforms(key,code,value) if available and needed else None
            verdict=('conflict' if observed=='conflict' or question is False
                     else 'insufficient_evidence' if not available
                     else 'pass')
            cells[code]=dict(effective=value,observation_status=observed,grade=f.get('grade','unobservable'),
                             declaration=declaration,declaration_status=statement,required_by_task=needed,
                             conforms_to_question=question,contract_verdict=verdict,sources=f.get('sources',[]),
                             detail=f.get('detail','No verified reader for this item in this retained job.'))
        confirmed=all(c['observation_status']=='confirmed' and c['sources'] for c in cells.values())
        comparable=key in COMMON or key in PROGRAM_SPECIFIC or key=='material_temperature_K' and codes[1]=='phits'
        relation='unverified';reason=None
        if comparable and confirmed:
            if same(cells[codes[0]]['effective'],cells[codes[1]]['effective'],atol=.0003 if key=='beam_sigma_mm' else .1 if key=='material_temperature_K' else 1e-8):
                relation='aligned'
            elif key in PROGRAM_SPECIFIC:
                reason=registrations.get(key)
                if isinstance(reason,str) and reason.strip():relation='registered_difference'
                else:relation='unaligned'
            else:relation='unaligned'
        verdict=status_of([c['contract_verdict'] for c in cells.values() if c['required_by_task']])
        if comparable and any(c['required_by_task'] for c in cells.values()) and relation=='unaligned':verdict='conflict'
        # Inventory-only rows describe uncertainty; they are never promoted to pass by an empty conjunction.
        if not any(c['required_by_task'] or c['declaration_status']!='not_provided' for c in cells.values()):
            verdict=status_of([c['contract_verdict'] for c in cells.values()])
        table.append(dict(id=key,title=FIELDS.get(key,key),sides=cells,contract_verdict=verdict,
                          comparison_state=relation,cross_code_applicable=comparable,registered_reason=reason))
    for row in record['table']:
        key='scoring.'+row['id'];cells={}
        for code,c in row['sides'].items():
            original=record['sides'][code]['observations'].get(row['id'],{})
            # Observed wrong values remain known; conformity is a separate predicate.
            available=(original.get('value') is not None and bool(original.get('source'))
                       and original.get('grade') in exit_spectrum.VERIFIED and not original.get('issue')
                       and record['sides'][code].get('identity') is not None)
            provided=key in claims.get(code,{})
            statement=('not_provided' if not provided else 'unverified' if not available else
                       'confirmed' if same(c['effective'],claims[code][key]) else 'conflict')
            verdict=('conflict' if c['status']=='conflict' else
                     'insufficient_evidence' if not c['confirmed'] else 'pass')
            cells[code]=dict(effective=c['effective'],observation_status='confirmed' if available else 'unverified',grade=c['observability'],
                             declaration=claims.get(code,{}).get(key),declaration_status=statement,
                             required_by_task=True,conforms_to_question=c['confirmed'] if available else None,contract_verdict=verdict,
                             sources=[dict(description=c['observability_source'])] if c['observability_source'] else [],
                             detail=c.get('detail'))
        known=all(c['observation_status']=='confirmed' for c in cells.values())
        equal=known and same(cells[codes[0]]['effective'],cells[codes[1]]['effective'])
        table.append(dict(id=key,title=SCORING_TITLES[row['id']],sides=cells,
                          contract_verdict=status_of([c['contract_verdict'] for c in cells.values()]),
                          comparison_state='aligned' if equal else 'unaligned' if known else 'unverified',
                          cross_code_applicable=True,registered_reason=None))
    blockers=[dict(id=r['id'],status=r['contract_verdict']) for r in table
              if r['contract_verdict']!='pass' and any(c['required_by_task'] for c in r['sides'].values())]
    blockers += [dict(id='scoring.'+key,status='conflict' if status=='conflict' else 'insufficient_evidence')
                 for side,key,status in record['pair']['blockers'] if side=='pair']
    declaration_blockers=[dict(id=r['id'],side=code,status='conflict' if c['declaration_status']=='conflict' else 'insufficient_evidence')
        for r in table for code,c in r['sides'].items()
        if c['declaration_status'] in ('conflict','unverified') or
        declarations_required and c['required_by_task'] and c['declaration_status']=='not_provided']
    # Always retain original observation and binding data; neither claims nor registrations can provide them.
    return dict(schema='mcpair-kyoto/1',contract='kyoto-'+codes[1]+'/1',
                review_status='not_determined_by_kernel',
                scope=dict(whole_input_assessed=False,inventory='listed Kyoto corners, with explicit unresolved items',
                           declarations_required=declarations_required,task='retained original input task and supported fixed host',
                           excluded=['arbitrary hosts/decks','production precision','detector/measurement response','unlisted internal parameters']),
                requested_task=dict(verdict=status_of([b['status'] for b in blockers]),blockers=blockers),
                declarations=dict(verdict=status_of([b['status'] for b in declaration_blockers])
                                  if declarations_required or any(claims.values()) else 'not_provided',blockers=declaration_blockers,
                                  scope='provided claims, plus missing required claims when requested'),
                record_requirements=dict(verdict=status_of([b['status'] for b in blockers+declaration_blockers]),
                                         scope='listed task requirements and supplied/required declarations; not whole-input acceptance'),
                scoring=dict(verdict='pass' if record['passed'] else status_of([b[2] for b in record['pair']['blockers']]),
                             scope=record['scope'],pair=record['pair']),
                table=table,sides=deepcopy(record['sides']),physical_inventory=physical_inventory(left,right),
                unresolved_inventory=[dict(id=r['id'],sides=[code for code,c in r['sides'].items() if c['observation_status']!='confirmed'])
                                      for r in table if any(c['observation_status']!='confirmed' for c in r['sides'].values())])
