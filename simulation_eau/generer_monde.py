#!/usr/bin/env python3
"""Génère un monde Fortress local à partir des paramètres, sans télécharger de modèle."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET
import yaml


def load_config(path):
    c = yaml.safe_load(Path(path).read_text())
    def finite(v):
        if isinstance(v, dict):
            for x in v.values(): finite(x)
        elif isinstance(v, list):
            for x in v: finite(x)
        elif v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)):
            raise ValueError('Chaque paramètre doit être un nombre fini, ou null pour les inerties.')
    finite(c)
    for section, keys in {'geometry': list(c['geometry']), 'mass': ['total_kg', 'propeller_kg'],
                          'water': ['density_kg_m3', 'air_density_kg_m3'],
                          'thrusters': ['spacing_m', 'diameter_m', 'thrust_coefficient', 'max_forward_n', 'max_reverse_n', 'slew_n_per_s'], 'control': list(c['control'])}.items():
        if any(c[section][k] <= 0 for k in keys): raise ValueError(f'Valeur non positive dans {section}')
    g, m = c['geometry'], c['mass']
    if m['total_kg'] <= 2*m['propeller_kg']: raise ValueError('Masse totale trop faible')
    if not math.isclose(g['hull_spacing']+g['hull_width'], g['width']): raise ValueError('Largeur incohérente avec les flotteurs')
    if g['hull_spacing'] <= g['hull_width']: raise ValueError('Flotteurs superposés')
    if g['hull_length'] >= g['length'] or g['hull_height'] >= g['height']*.7: raise ValueError('Enveloppe trop petite')
    for group in ('linear','quadratic'):
        if len(c['drag'][group]) != 6 or any(v < 0 for v in c['drag'][group]): raise ValueError('Six amortissements positifs requis')
    for v in (m['center_of_mass_m'], c['water']['current_m_s']):
        if len(v) != 3: raise ValueError('Vecteur de trois nombres requis')
    inertia=m['inertia_kg_m2']
    if inertia is not None:
        if len(inertia)!=3 or any(v<=0 for v in inertia) or 2*max(inertia)>sum(inertia): raise ValueError('Inerties non physiques')
    return c


def generate(config_path, output_path):
    c = load_config(config_path); g=c['geometry']; m=c['mass']; t=c['thrusters']
    def add(parent, tag, text=None, **attrs):
        e=ET.SubElement(parent,tag,attrs)
        if text is not None: e.text=str(text)
        return e
    def pose(parent, xyz, rpy=(0,0,0)): add(parent,'pose',' '.join(map(str,(*xyz,*rpy))))
    def box(parent,name,xyz,size,color,collision=True):
        v=add(parent,'visual',name=name);pose(v,xyz)
        geo=add(v,'geometry');add(add(geo,'box'),'size',' '.join(map(str,size)))
        mat=add(v,'material');add(mat,'ambient',color);add(mat,'diffuse',color)
        if collision:
            col=add(parent,'collision',name=name+'_collision');pose(col,xyz)
            geo=add(col,'geometry');add(add(geo,'box'),'size',' '.join(map(str,size)))
    def inertial(parent,mass,xyz,values):
        i=add(parent,'inertial');pose(i,xyz);add(i,'mass',mass);j=add(i,'inertia')
        for key,value in zip(('ixx','iyy','izz'),values):add(j,key,value)
        for key in ('ixy','ixz','iyz'):add(j,key,0)
    def plugin(parent,library,name):return add(parent,'plugin',filename='ignition-gazebo-'+library+'-system',name='ignition::gazebo::systems::'+name)
    sdf=ET.Element('sdf',version='1.8');world=add(sdf,'world',name='sealug_bassin')
    add(world,'gravity','0 0 -9.81');ph=add(world,'physics',name='physics',type='ignored');add(ph,'max_step_size',0.001);add(ph,'real_time_factor',1)
    for lib,name in [('physics','Physics'),('user-commands','UserCommands'),('scene-broadcaster','SceneBroadcaster')]:plugin(world,lib,name)
    buoy=plugin(world,'buoyancy','Buoyancy');graded=add(buoy,'graded_buoyancy');add(graded,'default_density',c['water']['density_kg_m3'])
    change=add(graded,'density_change');add(change,'above_depth',0);add(change,'density',c['water']['air_density_kg_m3']);add(buoy,'enable','sealug_eau')
    scene=add(world,'scene');add(scene,'ambient','0.6 0.6 0.6 1');add(scene,'background','0.65 0.8 0.92 1')
    light=add(world,'light',name='sun',type='directional');pose(light,(0,0,10));add(light,'direction','-0.3 0.2 -1');add(light,'diffuse','0.9 0.9 0.9 1');add(light,'cast_shadows','true')
    water=add(world,'model',name='eau_visuelle');add(water,'static','true');link=add(water,'link',name='surface')
    box(link,'surface',(0,0,-0.002),(20,20,0.002),'0.05 0.42 0.65 0.65',False)
    # Fond solide à 1 m, la surface d'eau n'a aucune collision.
    floor=add(world,'model',name='fond');add(floor,'static','true');link=add(floor,'link',name='fond')
    box(link,'fond',(0,0,-1.05),(20,20,0.1),'0.65 0.57 0.38 1')
    model=add(world,'model',name='sealug_eau');add(model,'self_collide','false');pose(model,(0,0,-0.012))
    body=add(model,'link',name='base_link')
    bm=m['total_kg']-2*m['propeller_kg'];L,W,H=g['length'],g['width'],g['height']
    inertia=m['inertia_kg_m2'] or [bm*(W*W+H*H)/12,bm*(L*L+H*H)/12,bm*(L*L+W*W)/12]
    inertial(body,bm,m['center_of_mass_m'],inertia)
    offset=(L-g['hull_length'])/2
    for side,sign in [('gauche',1),('droite',-1)]:
        y=sign*g['hull_spacing']/2
        box(body,'flotteur_'+side,(offset,y,g['hull_height']/2),(g['hull_length'],g['hull_width'],g['hull_height']),'0.03 0.4 0.8 1',False)
        # Petites tranches : restitue le couple de rappel longitudinal sur Fortress.
        for k in range(16):
            col=add(body,'collision',name=f'volume_{side}_{k}')
            x=offset-g['hull_length']/2+(k+0.5)*g['hull_length']/16
            pose(col,(x,y,g['hull_height']/2))
            geo=add(col,'geometry');add(add(geo,'box'),'size',f"{g['hull_length']/16} {g['hull_width']} {g['hull_height']}")
        box(body,'avant_'+side,(L/2-0.015,y,g['hull_height']-0.001),(0.03,g['hull_width'],0.002),'0.9 0.15 0.05 1',False)
    deck_top=g['hull_height']+0.005
    box(body,'pont',(0,0,g['hull_height']+0.0025),(L*.65,W*.8,0.005),'0.92 0.95 0.98 1')
    box(body,'boitier',(-L*.05,0,(H+deck_top)/2),(L*.28,W*.35,H-deck_top),'0.08 0.12 0.18 1')
    for side,sign in [('left',1),('right',-1)]:
        prop=add(model,'link',name=side+'_propeller');pose(prop,(t['position_x_m'],sign*t['spacing_m']/2,t['position_z_m']))
        pm=m['propeller_kg'];rad=t['diameter_m']/2
        inertial(prop,pm,(0,0,0),[max(pm*rad*rad/2,1e-8),max(pm*(3*rad*rad+.02**2)/12,1e-8),max(pm*(3*rad*rad+.02**2)/12,1e-8)])
        box(prop,'helice',(0,0,0),(0.02,0.003,t['diameter_m']),'0.1 0.1 0.12 1',False)
        joint=add(model,'joint',name=side+'_propeller_joint',type='revolute');add(joint,'parent','base_link');add(joint,'child',side+'_propeller')
        axis=add(joint,'axis');add(axis,'xyz','1 0 0');limit=add(axis,'limit');add(limit,'lower',-1e16);add(limit,'upper',1e16)
        thr=plugin(model,'thruster','Thruster');add(thr,'namespace','sealug_eau');add(thr,'joint_name',side+'_propeller_joint')
        for key,value in [('fluid_density',c['water']['density_kg_m3']),('propeller_diameter',t['diameter_m']),('thrust_coefficient',t['thrust_coefficient']),('velocity_control','true'),('max_thrust_cmd',t['max_forward_n']),('min_thrust_cmd',-t['max_reverse_n'])]:add(thr,key,value)
    hydro=plugin(model,'hydrodynamics','Hydrodynamics');add(hydro,'link_name','base_link');add(hydro,'default_current',' '.join(map(str,c['water']['current_m_s'])))
    for name,value in zip(('xU','yV','zW','kP','mQ','nR'),c['drag']['linear']):add(hydro,name,-value)
    for name,value in zip(('xUabsU','yVabsV','zWabsW','kPabsP','mQabsQ','nRabsR'),c['drag']['quadratic']):add(hydro,name,-value)
    for name in ('xDotU','yDotV','zDotW','kDotP','mDotQ','nDotR'):add(hydro,name,0)
    odom=plugin(model,'odometry-publisher','OdometryPublisher');add(odom,'dimensions',3);add(odom,'odom_publish_frequency',50);add(odom,'odom_topic','/sealug_eau/odometry');add(odom,'odom_frame','world');add(odom,'robot_base_frame','base_link')
    ET.indent(sdf);ET.ElementTree(sdf).write(output_path,encoding='utf-8',xml_declaration=True)
    capacity=2*g['hull_length']*g['hull_width']*g['hull_height']*c['water']['density_kg_m3']
    print(f'Monde généré : {output_path}; masse {m["total_kg"]} kg ; capacité des flotteurs seuls {capacity:.3f} kg')
    if m['total_kg']>=capacity:print('ATTENTION : les flotteurs seuls ne suffisent pas à porter cette masse.')
    return c

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--config',default=str(Path(__file__).with_name('parametres.yaml')));a.add_argument('--output',required=True);args=a.parse_args();generate(args.config,args.output)
