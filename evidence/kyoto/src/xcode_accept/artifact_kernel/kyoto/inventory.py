"""Track the existing physical inventory without importing its Fe defaults as facts."""
# References point to facts in this record, not historical expected/default values.
ROWS = [
 ('P01','物理包身份',['physics_model'],False),
 ('P02','INCL 配置组合',['cluster_setting'],True),
 ('P03','团簇／聚并',['cluster_setting'],True),
 ('P04','团簇质量上限',[],False),
 ('P05','核子平均势',['incl.potential'],False),
 ('P06','π 势',['incl.pion_potential'],False),
 ('P07','碰撞局部能量',['incl.local_energy_bb','incl.local_energy_pi'],False),
 ('P08','返回 spectator',['incl.back_to_spectator'],False),
 ('P09','核内库仑处理',['incl.coulomb'],False),
 ('P10','核内 NN／πN 截面选项',['incl.cross_sections'],True),
 ('P11','Pauli 阻塞',[],False),
 ('P12','核初态与相关',[],False),
 ('P13','质量与分离能',['incl.use_real_masses'],True),
 ('P14','级联终止／预平衡衔接',[],False),
 ('P15','退激发链',['deexcitation'],True),
 ('P16','重碎片蒸发',['deexcitation'],True),
 ('P17','其他退激通道',['other_deexcitation_channels'],True),
 ('P18','外层反应截面',['proton_reaction_cross_section'],True),
 ('P19','次级弹性／再相互作用',['neutron_dispatch'],True),
 ('P20','带电粒子能损、涨落、步长',['charged_energy_loss'],True),
 ('P21','模型切换能量',['neutron_dispatch','proton_model_ranges'],True),
 ('P22','质子输运截止',['proton_cut_MeV'],False),
 ('P23','中子输运截止',['neutron_cut'],True),
 ('P24','γ/e± 产生阈',['production_cuts','production_energy_equivalent'],True),
 ('P25','γ/e± 输运截止',['em_transport_cuts'],False),
 ('P26','反冲产生阈',['recoil_cut_mm'],False),
 ('P27','δ 电子产生阈',['delta_ray_cut_MeV'],False),
 ('P28','低能中子库',['neutron_library'],False),
 ('P29','材料／核数据温度',['material_temperature_K','data_temperature_K'],True),
 ('P30','低能中子处理范围',['neutron_dispatch'],True),
 ('P31','光核过程',['photonuclear'],False),
 ('P32','电核过程',['electronuclear'],False),
]


def physical_inventory(*sides):
    result=[]
    for key,title,refs,partial in ROWS:
        cells={}
        for side in sides:
            if key=='P02' and side['code']!='g4':
                cells[side['code']]=dict(facts=[],coverage='not_applicable',detail='G4 INCL configuration-combination row; no mapping from FLUKA default coalescence.')
                continue
            known=[r for r in refs if side.get('facts',{}).get(r,{}).get('status')=='confirmed']
            cells[side['code']]=dict(facts=known,
                coverage='partial' if known and (partial or len(known)!=len(refs)) else 'read' if known else 'unverified')
        result.append(dict(id=key,title=title,sides=cells,
                           disposition='retain program-specific facts and explicit unknowns; no implied equality'))
    return result
