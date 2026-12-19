"""Packed, script-free Cycles materials for the editable layout.
Created with to_blender.py. The final motion picture uses the separate GLSL renderer.
"""
import math,bpy
import numpy as np
from pathlib import Path
from functools import lru_cache
dest=next(Path(__file__).resolve().parent.glob('01_*'))/'三维工程'
# Build material networks with named, left-to-right groups.
class Graph:
    def __init__(self,tree):
        self.tree=tree
    def make(self,kind,label,x,y):
        n=self.tree.nodes.new('ShaderNode'+kind)
        n.label=label;n.location=(x,y)
        return n
    def wire(self,source,socket):
        if isinstance(source,bpy.types.NodeSocket):self.tree.links.new(source,socket)
        elif socket.type=='RGBA' and isinstance(source,(int,float)):socket.default_value=(source,source,source,1.)
        else:socket.default_value=source
    def op(self,mode,a,b,x,y):
        nd=self.make('Math',mode.replace('_',' ').title(),x,y)
        nd.operation=mode
        self.wire(a,nd.inputs[0]);self.wire(b,nd.inputs[1])
        return nd.outputs[0]
    def mix(self,a,b,fraction,x,y,label='Glaze',method='MIX'):
        nd=self.make('MixRGB',label,x,y);nd.blend_type=method
        for i,src in enumerate((fraction,a,b)):self.wire(src,nd.inputs[i])
        return nd.outputs[0]
    def ramp(self,src,left,right,x,y,label='Patina'):
        n=self.make('ValToRGB',label,x,y)
        self.wire(src,n.inputs[0])
        a,b=n.color_ramp.elements
        a.position=left;b.position=right
        n.color_ramp.interpolation='EASE'
        return n.outputs[0]
    def tex(self,src,vector,x,y,flat=False):
        n=self.make('TexImage',src.name,x,y)
        n.image=src;n.width=227
        self.wire(vector,n.inputs[0])
        if flat:n.projection='FLAT';n.extension='CLIP'
        else:n.projection='BOX';n.projection_blend=.18
        return n.outputs[0]
    def noise(self,src,size,x,y,label='Wear',rough=.662):
        n=self.make('TexNoise',label,x,y)
        self.wire(src,n.inputs['Vector']);n.inputs['Scale'].default_value=size
        n.inputs['Roughness'].default_value=rough;n.inputs['Detail'].default_value=4.
        return n.outputs['Fac']
@lru_cache(None)
def img(name,noncolor=False):
    file=dest/('天光' if name.endswith('.hdr') else '材质')/name
    im=bpy.data.images.load(str(file),check_existing=True)
    if noncolor:im.colorspace_settings.name='Non-Color'
    im.pack()
    im.filepath='//'+file.parent.name+'/'+file.name
    return im
@lru_cache(None)
def insignia():
    # Cylindrical coordinates and dimensions follow the mould in surface.glsl.
    y,x=np.mgrid[-.071:.071:640j,-.071:.071:640j]
    a=abs(np.hypot(x,y)-.049)-.00197
    b=np.maximum(abs(np.hypot(x,y-.012)-.017)-.00168,-y)
    c=np.abs(y+.013-.0038*np.sin(151.*x))-.00144
    d=np.abs(y+.024-.0038*np.sin(151.*x))-.00144
    mark=np.minimum(np.minimum(a,b),np.maximum(abs(x)-.033,np.minimum(c,d)))
    g=np.clip(.5-mark/.0016,0.,1.)
    rgba=np.stack([g,g,g,np.ones_like(g)],axis=-1).astype('f')
    im=bpy.data.images.new('BELL 07 • Foundry mark',width=640,height=640,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(rgba.ravel())
    im.update();im.pack()
    return im
NAMES={0:'Base',1:'Forged iron',2:'Bell bronze',3:'Beacon',4:'Reservoir ice',5:'Vermilion enamel',6:'Ivory enamel',7:'Oxidised hardware',8:'Salt crystals',9:'Salt plates',11:'Weathered hull',20:'Vault / wall',21:'Vault / shutters',22:'Vault / optics',23:'Vault / key',24:'Drop',25:'Lamella',26:'Crown',27:'Rebound',28:'Drops',30:'Crown rim',31:'Ocean',32:'Lightning',33:'Condensation',34:'White water'}
@lru_cache(None)
def make(k):
    label=NAMES.get(k,'Colour')
    ma=bpy.data.materials.new(f'{k:02d} · {label}')
    ma.use_nodes=True
    graph=Graph(ma.node_tree)
    new=graph.make;wire=graph.wire;op=graph.op
    bs=ma.node_tree.nodes.get('Principled BSDF')
    bs.location=(465,240)
    ma.node_tree.nodes.get('Material Output').location=(816,217)
    def setin(label,src):wire(src,bs.inputs[label])
    crd=new('TexCoord','Object space',-1620,380).outputs['Object']
    ink=new('VertexColor','Original paint',-838,707);ink.layer_name='Ink'
    tint=ink.outputs['Color']
    bump=None
    strength=.297;distance=.0039
    rough=.58;metal=.0
    if k in [2,5,6,7,1,11,20,21,23]:
        bell=k==2
        size=1.81 if bell else .673 if k in (1,7,5,6) else .28
        scale=new('VectorMath','Metres',-1380,227);scale.operation='SCALE'
        wire(crd,scale.inputs['Vector']);scale.inputs['Scale'].default_value=size
        pos=scale.outputs['Vector']
        grunge=graph.tex(img(('rust_coarse_01' if bell else 'rusty_metal_03')+'_Diffuse.jpg'),pos,-1045,233)
        stain=graph.noise(pos,9.6,-1073,-135,'Oxidation')
        pits=graph.noise(pos,166.,-1064,-481,'Micropores',.584)
        iron=graph.tex(img('rusty_painted_metal_Rough.jpg',True),pos,-1052,-848)
        scuff=graph.mix(stain,iron,.238,-793,-227,'Water stains')
        mask=graph.ramp(scuff,.532 if k in [5,6] else .526 if bell else .496,.679 if k in [5,6] else .654 if bell else .632,-539,-49)
        if bell:
            bronze=graph.mix((.231,.081,.025,1.),(.823,.508,.221,1.),pits,-551,802,'Cast alloy')
            age=graph.mix(bronze,(.034,.088,.071,1.),mask,-302,755,'Verdigris')
            main=graph.mix(age,grunge,.368,-48,755,'Pitting','MULTIPLY')
            uv=new('Attribute','Foundry coordinates',-816,-654);uv.attribute_name='MakerUV'
            stamp=graph.tex(insignia(),uv.outputs['Vector'],-545,-605,True)
            tint=graph.mix(main,(.009,.006,.002,1.),stamp,188,733,'Recessed hallmark')
            bump=op('SUBTRACT',scuff,op('MULTIPLY',stamp,.213,-255,-711),-18,-597)
            # The crest briefly picks up the return of the sun on the third roll.
            setin('Emission Color',graph.mix(.0,(1.,.507,.123,1.),stamp,184,976,'Sunglint'))
            for index in range(112*24,116*24+1,2):
                sec=(index+.5)/24
                flash=.271*math.exp(-((sec-112.355)*6.1)**2)+.124*math.exp(-((sec-113.81)*6.02)**2)
                flash+=1.436*math.exp(-((sec-114.594)*6.88)**2)
                socket=bs.inputs['Emission Strength']
                socket.default_value=flash
                socket.keyframe_insert(data_path='default_value',frame=index+1)
            metallic=.746
            metal=op('SUBTRACT',metallic,op('MULTIPLY',mask,.412,-301,-58),-68,-60)
            rough=graph.mix(.286,.562,mask,-509,372,'Bronze finish')
            strength=.418;distance=.0018
            setin('Coat Weight',.121)
        else:
            ash=graph.mix(tint,grunge,.41,-408,631,'Base wear','MULTIPLY')
            scab=graph.mix(grunge,(.221,.051,.012,1.),.327,-423,407,'Exposed iron')
            tint=graph.mix(ash,scab,mask,-112,570,'Chips')
            rough=graph.mix(.295 if k in [5,6] else .39,.84,mask,-170,181,'Roughness')
            metal=.361 if k in [5,6] else .684
            bump=graph.mix(iron,pits,.33,-224,-426,'Fine pitting')
            if k in [5,6]:
                setin('Coat Weight',.296);setin('Coat Roughness',.213)
    elif k==9:
        rough=.787
        tex=graph.noise(crd,61.,-730,-131,'Crystalline erosion')
        bump=graph.mix(tex,graph.noise(crd,271.,-732,-469,'Salt grit'),.337,-408,-294,'Ridges')
        strength=.327;distance=.012
    elif k in (3,22,32):
        setin('Emission Color',tint)
        setin('Emission Strength',5.6 if k==22 else 9.3 if k==32 else 2.3)
        rough=.28
    elif k in (4,24,25,26,27,28,30,31,33,34):
        if k==4:
            v=new('TexVoronoi','Internal stress',-1112,326)
            v.feature='DISTANCE_TO_EDGE'
            wire(crd,v.inputs['Vector']);v.inputs['Scale'].default_value=6.1
            crystal=graph.ramp(v.outputs['Distance'],.001,.018,-826,358,'Fracture')
            tint=graph.mix((.53,.734,.86,1.),(.18,.373,.54,1.),crystal,-489,311,'Blue ice')
            bump=graph.noise(crd,37.13,-732,-121,'Fracture surface')
            strength=.38;distance=.006
        elif k==31:
            tint=(.012,.102,.141,1.)
            bump=graph.noise(crd,34.,-684,-78,'Capillary waves',.497)
            strength=.157;distance=.0064
            geo=new('NewGeometry','Underside',-1427,922)
            rim=new('VectorMath','Snell window',-1195,930)
            rim.operation='DOT_PRODUCT'
            wire(geo.outputs['Normal'],rim.inputs[0]);wire(geo.outputs['Incoming'],rim.inputs[1])
            window=graph.ramp(rim.outputs['Value'],.61,.824,-957,898,'Critical angle')
            mask=graph.noise(crd,3.3,-926,567,'Incoming shafts')
            rays=graph.mix((.018,.151,.198,1.),(.299,1.18,1.45,1.),window,-643,883,'Open water')
            setin('Emission Color',graph.mix(rays,mask,.793,-332,865,'Transmission','MULTIPLY'))
            e=bs.inputs['Emission Strength']
            for fr,v in [(2436,0.),(2437,1.381),(2520,1.381),(2521,0.)]:
                e.default_value=v;e.keyframe_insert(data_path='default_value',frame=fr)
        elif k==34:
            tint=(.418,.704,.879,1.)
        else:tint=(.836,.945,1.,1.)
        setin('Transmission Weight',.458 if k==4 else .216 if k==31 else .468 if k==34 else .967)
        setin('IOR',1.31 if k==4 else 1.333)
        rough=.15 if k==4 else .099 if k==31 else .23 if k==34 else .027
    else:
        rough=.673
        if k==0:
            setin('Emission Color',tint);setin('Emission Strength',.023)
    setin('Base Color',tint);setin('Roughness',rough);setin('Metallic',metal)
    if bump is not None:
        relief=new('Bump','Microsurface',205,-327)
        relief.inputs['Strength'].default_value=strength
        relief.inputs['Distance'].default_value=distance
        wire(bump,relief.inputs['Height']);setin('Normal',relief.outputs[0])
    return ma

def materials(me,v,idx):
    # A rig can contain differently finished metals. Store material slots per polygon.
    kinds=np.rint(v[idx[:,0],9]).astype('i')
    unique,slots=np.unique(kinds,return_inverse=True)
    if 2 in unique:
        uv=np.zeros((len(v),3),'f')
        uv[:,0]=np.arctan2(v[:,0],v[:,2])*(.173/.142)+.5
        uv[:,1]=(v[:,1]+.313)/.142+.5
        attr=me.attributes.new(name='MakerUV',type='FLOAT_VECTOR',domain='POINT')
        attr.data.foreach_set('vector',uv.ravel())
    for k in unique:me.materials.append(make(int(k)))
    me.polygons.foreach_set('material_index',slots.astype('i').ravel())
    me.update()
def lighting(scene,sun,d):
    scene.world.use_nodes=True
    tree=scene.world.node_tree
    tree.nodes.clear()
    graph=Graph(tree)
    bg=graph.make('Background','Sky light',1460,300)
    out=graph.make('OutputWorld','World',1700,300)
    graph.wire(bg.outputs[0],out.inputs['Surface'])
    worlds=[('stars',0.,130.,1.21,(.984,.962,1.),3.1),
            ('salt',18.,40.,.93,(1.,.527,.213),6.74),
            ('entry',69.,76.,1.21,(1.,.243,.066),1.6),
            ('plume',76.,82.,1.46,(1.,.217,.046),5.642),
            ('mist',82.,91.,1.11,(1.,.646,.381),2.296),
            ('squall',91.,101.5,1.3,(.52,.657,1.),.783),
            ('below',101.5,105.,2.96,(.21,.707,1.),.81),
            ('break',105.,108.25,1.39,(1.,.631,.37),2.227),
            ('morning',108.25,120.,1.12,(1.,.633,.363),5.18)]
    def key(inp,v,fr):
        inp.default_value=v;inp.keyframe_insert(data_path='default_value',frame=fr)
    slots=[]
    for i,(name,a,b,gain,rgb,energy) in enumerate(worlds):
        env=graph.make('TexEnvironment',name.title(),-1143+278*i,807)
        env.width=238;env.image=img(name+'.hdr')
        if i==0:result=env.outputs['Color']
        else:
            result=graph.mix(result,env.outputs['Color'],0.,-1143+278*i,320,name.title())
            fx=result.node.inputs[0]
            for fr,v in [(int(a*24),0.),(int(a*24)+1,1.),(int(b*24),1.),(int(b*24)+1,0.)]:
                key(fx,v,fr)
        if i>0:slots.append((a,b,gain,rgb,energy))
    # The tracked sun comes up behind the physical globe in the first shot.
    direction=graph.make('TexCoord','Celestial coordinates',996,1423)
    dot=graph.make('VectorMath','Sun disc',1224,1396)
    dot.operation='DOT_PRODUCT'
    graph.wire(direction.outputs['Generated'],dot.inputs[0])
    for frame,_,_,s,_ in d['camera'][:216]:
        key(dot.inputs[1],(s[0],-s[2],s[1]),frame)
    delta=graph.op('SUBTRACT',1.000031,dot.outputs['Value'],1447,1362)
    halo=graph.op('DIVIDE',.000761,delta,1672,1354)
    disk=graph.op('LESS_THAN',delta,.000098,1681,1108)
    light=graph.op('ADD',halo,graph.op('MULTIPLY',disk,14.913,1880,1061),2071,1294)
    col=graph.mix(light,(1.,.581,.165,1.),1.,2265,1246,'Corona','MULTIPLY')
    onset=graph.mix(result,col,0.,2518,741,'First light','ADD')
    for fr,v in [(1,1.),(216,1.),(217,0.)]:key(onset.node.inputs[0],v,fr)
    bg.location=(2761,743);out.location=(2987,736)
    graph.wire(onset,bg.inputs['Color'])
    slots+=[(0.,18.,1.21,(1.,.941,.821),4.33),(40.,69.,1.387,(.966,.982,1.),4.21),(120.,130.,1.2,(.877,.926,1.),4.624)]
    for a,b,f,rgb,energy in sorted(slots):
        for fr in (round(a*24)+1,round(b*24)):
            key(bg.inputs['Strength'],f,fr)
            sun.energy=energy;sun.color=rgb
            sun.keyframe_insert(data_path='energy',frame=fr)
            sun.keyframe_insert(data_path='color',frame=fr)
    scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=32;scene.cycles.preview_samples=8
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=6;scene.cycles.transmission_bounces=5
    scene.cycles.sample_clamp_indirect=5.641
    scene.render.threads_mode='FIXED';scene.render.threads=6
    scene.render.resolution_percentage=50
    scene.view_settings.view_transform='AgX'
    try:scene.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    print('Packed material and lighting images',sum(1 for image in bpy.data.images if image.packed_file),flush=True)

def rig(scene,d):
    """A fill, two soft sources, and a finite layer of low mist."""
    from mathutils import Vector
    coll=bpy.data.collections.new('00 | Lighting')
    scene.collection.children.link(coll)
    def place(name,data,at,aim):
        o=bpy.data.objects.new(name,data)
        coll.objects.link(o)
        o.location=at
        o.rotation_euler=(Vector(aim)-Vector(at)).to_track_quat('-Z','Y').to_euler()
        o['lighting_rig']=True
        return o
    def soft(name,kind,pos,aim,w,h):
        a=bpy.data.lights.new(name,type=kind)
        if kind=='AREA':
            a.shape='RECTANGLE';a.size=w;a.size_y=h
            a.volume_factor=0.
        else:a.angle=.974
        place(name,a,pos,aim)
        return a
    shoulder=soft('KEY | high softbox','AREA',(-2.537,-3.76,3.91),(0,0,1.71),2.73,3.36)
    bounce=soft('FILL | harbour bounce','AREA',(3.36,-4.631,2.33),(0.,0.,1.67),4.38,4.11)
    cool=soft('FILL | sky','SUN',(2.,-3.,2.61),(0,0,1.),1.,1.)
    water=soft('FILL | submerged bounce','AREA',(-1.944,-1.83,.828),(.2,.0,1.41),2.43,1.319)
    water.color=(.062,.608,1.)
    for frame,watts in [(2436,0.),(2437,58.),(2520,58.),(2521,0.)]:
        water.energy=watts;water.keyframe_insert(data_path='energy',frame=frame)
    # A local scattering medium keeps the distant wreck in aerial perspective.
    box=bpy.data.meshes.new('Atmosphere extent')
    box.from_pydata([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[],
      [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    box.update()
    fog=place('AIR | salt and mist',box,(0.,38.,8.),(0.,38.,0.))
    fog.rotation_euler=(0.,0.,0.)
    fog.scale=(163.,155.,11.)
    fog.display_type='WIRE';fog.hide_viewport=True
    ma=bpy.data.materials.new('Air · local fog');ma.use_nodes=True
    tree=ma.node_tree;tree.nodes.clear()
    g=Graph(tree)
    geom=g.make('NewGeometry','Height',-930,477)
    sep=g.make('SeparateXYZ','Elevation',-724,477)
    g.wire(geom.outputs['Position'],sep.inputs[0])
    profile=g.make('MapRange','Near the seabed',-516,477)
    profile.clamp=True
    g.wire(sep.outputs['Z'],profile.inputs[0])
    for idx,val in enumerate([.0,7.7,1.,.083]):profile.inputs[idx+1].default_value=val
    density=g.op('MULTIPLY',profile.outputs[0],.014,-263,475)
    air=g.make('VolumeScatter','Salt and mist',4,466)
    air.inputs['Anisotropy'].default_value=.532
    g.wire(density,air.inputs['Density'])
    out=g.make('OutputMaterial','Mist',251,457)
    g.wire(air.outputs[0],out.inputs['Volume'])
    box.materials.append(ma)
    daylight=(1.,.743,.456)
    dusk=(.397,.637,1.)
    bone=(1.,.937,.827)
    slots=[
      (0,18,0.,0.,.25,.0,dusk,bone),
      (18,40,119.,83.,.393,.00947,daylight,(1.,.817,.631)),
      (40,69,411.,392.,.541,0.,(.51,.77,1.),dusk),
      (69,76,96.,74.,.33,.0215,(1.,.408,.166),(.885,.693,.697)),
      (76,82,172.,18.,.091,0.,(1.,.331,.067),bone),
      (82,91,89.,68.,.42,.032,dusk,(.746,.859,1.)),
      (91,101.5,53.,94.,.261,.024,dusk,dusk),
      (101.5,105,152.,111.,.72,.084,(.147,.601,1.),(.06,.547,1.)),
      (105,108.25,119.,143.,.363,.0167,bone,(.747,.821,1.)),
      (108.25,120,102.,98.,.422,.00916,daylight,(1.,.911,.747)),
      (120,130,0.,0.,.25,0.,dusk,bone)]
    for a,b,q1,q2,fill,amt,col,aircol in slots:
        for fr in [int(a*24)+1,int(b*24)]:
            for data,w,c in [(shoulder,q1,col),(bounce,q2,dusk),(cool,fill,dusk)]:
                data.energy=w;data.color=c
                data.keyframe_insert(data_path='energy',frame=fr)
                data.keyframe_insert(data_path='color',frame=fr)
            density.node.inputs[1].default_value=amt
            density.node.inputs[1].keyframe_insert(data_path='default_value',frame=fr)
            air.inputs['Color'].default_value=(*aircol,1.)
            air.inputs['Color'].keyframe_insert(data_path='default_value',frame=fr)
            fog.hide_render=amt==0.
            fog.keyframe_insert(data_path='hide_render',frame=fr)
    # The astronomical plate is not a shadow catcher for nearby miniature ice.
    for ob in scene.objects:
        if not ob.name.startswith('11 | PLANET'):continue
        ma=bpy.data.materials.new('Globe · '+ob.name.split(' • ')[-1])
        ma.use_nodes=True
        nodes=ma.node_tree;nodes.nodes.clear();gr=Graph(nodes)
        name=ob.name.split(' • ')[-1]
        is_ring=name=='reservoir'
        is_blue=name=='ocean'
        if is_ring:
            src=gr.make('VertexColor','Ice bands',-506,586);src.layer_name='Ink'
            def vect(mode,label,u,v,x,y):
                nd=gr.make('VectorMath',label,x,y);nd.operation=mode
                gr.wire(u,nd.inputs[0])
                if v is not None:gr.wire(v,nd.inputs[1])
                return nd
            geo=gr.make('NewGeometry','Ring position',-1813,516)
            tc=gr.make('TexCoord','Orbital space',-1837,73)
            p=geo.outputs['Position']
            q=vect('DOT_PRODUCT','Distance along sun',p,(-.896,.154,.414),-1597,712)
            for frame in (217,432,1489,1656):
                s=d['camera'][frame-1][3]
                q.inputs[1].default_value=(s[0],-s[2],s[1])
                q.inputs[1].keyframe_insert(data_path='default_value',frame=frame)
            proj=gr.op('MINIMUM',q.outputs['Value'],0.,-1326,725)
            r2=vect('DOT_PRODUCT','Squared radius',p,p,-1591,361).outputs['Value']
            dist=gr.op('SUBTRACT',r2,gr.op('MULTIPLY',proj,proj,-1126,702),-911,470)
            glow=gr.ramp(gr.op('MULTIPLY',dist,.5,-713,408),.453,.552,-493,354,'Globe shadow')
            radius=vect('LENGTH','Orbital radius',tc.outputs['Object'],None,-1592,32).outputs['Value']
            streak=gr.noise(radius,91.,-1331,109,'Filaments',.532)
            thin=gr.ramp(streak,.328,.636,-1084,104,'Density')
            hue=gr.mix((.043,.083,.158,1.),(.96,1.08,1.224,1.),glow,-131,361,'Earthshine')
            albedo=gr.mix(src.outputs['Color'],hue,1.,61,714,'Occlusion','MULTIPLY')
            texel=gr.mix(albedo,thin,.684,264,361,'Dust lanes','MULTIPLY')
            e=1.291
        else:
            tex=gr.make('TexEnvironment','Terrain • '+name,-966,880)
            tex.image=img('globe_'+name+'.hdr')
            tc=gr.make('TexCoord','Planetary coordinates',-1390,858)
            align=gr.make('VectorRotate','North pole',-1187,859)
            align.rotation_type='X_AXIS'
            gr.wire(tc.outputs['Object'],align.inputs['Vector'])
            align.inputs['Angle'].default_value=math.pi*.5
            gr.wire(align.outputs[0],tex.inputs['Vector'])
            surface=gr.mix(tex.outputs[0],(1.13,1.152,1.243,1.) if is_blue else (1.483,1.164,.983,1.),1.,-704,857,'Terrain tint','MULTIPLY')
            geo=gr.make('NewGeometry','Orientations',-1441,477)
            dot=gr.make('VectorMath','Solar elevation',-1185,463)
            dot.operation='DOT_PRODUCT'
            gr.wire(geo.outputs['Normal'],dot.inputs[0])
            direction=dot.inputs[1]
            for frame,_,_,s,_ in d['camera']:
                if frame>432 and frame<961 or frame>1656 and frame<2881:continue
                if frame<217 and frame%3!=1 and frame!=216:continue
                if frame>=217 and frame not in (217,432,961,1488,1489,1656,2881,3120):continue
                direction.default_value=(s[0],-s[2],s[1])
                direction.keyframe_insert(data_path='default_value',frame=frame)
            high=gr.op('MAXIMUM',dot.outputs['Value'],0.,-975,424)
            day=gr.op('POWER',high,.671,-763,441)
            base=gr.op('ADD',day,.0081,-560,426)
            bright=gr.mix(surface,base,1.,-316,833,'Terminator','MULTIPLY')
            incoming=gr.make('VectorMath','Angle to eye',-1191,22)
            incoming.operation='DOT_PRODUCT'
            gr.wire(geo.outputs['Normal'],incoming.inputs[0])
            gr.wire(geo.outputs['Incoming'],incoming.inputs[1])
            dist=gr.op('SUBTRACT',1.,incoming.outputs['Value'],-944,0)
            edge=gr.op('POWER',dist,2.32,-717,-5)
            veil=gr.ramp(gr.op('ADD',dot.outputs['Value'],.2,-906,-207),.032,.47,-666,-253,'Air glow')
            mist=gr.op('MULTIPLY',edge,veil,-295,63)
            texel=gr.mix(bright,(.125,.49,1.282,1.) if is_blue else (1.45,.59,.143,1.),mist,-29,664,'Limb','ADD')
            e=1.62 if is_blue else 1.568
        em=gr.make('Emission','Surface radiance',483,627)
        em.inputs['Strength'].default_value=e
        gr.wire(texel,em.inputs['Color'])
        gr.wire(em.outputs[0],gr.make('OutputMaterial','Planet',715,613).inputs[0])
        ob.data.materials[0]=ma
        ob.visible_shadow=False;ob.visible_diffuse=False
