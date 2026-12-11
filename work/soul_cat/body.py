# Long, low feline trunk, narrow waist and powerful haunches.
bits=[ell('Sculpt_Ribcage',(0,.005,.656),(.209,.480,.224),skin,'body',36,24),ell('Sculpt_Chest',(0,-.326,.677),(.235,.265,.244),skin,'body',36,24),ell('Sculpt_Waist',(0,.292,.609),(.173,.282,.180),skin,'body',32,22),ell('Sculpt_Loin',(0,.491,.658),(.208,.245,.213),skin,'body',32,22),ell('Sculpt_BackArch',(0,.019,.837),(.115,.425,.098),skin,'body',36,24),ell('Sculpt_Neck',(0,-.482,.817),(.174,.223,.185),skin,'body',36,24)]
torso=union('Body_FelineTorsoAndNeck',bits,.006,.31,'body');drivers['body']=[torso];pivots['body']=(0,.03,.67)
for side,s in [('L',1),('R',-1)]:
    shoulder=Vector((s*.226,-.331,.737));elbow=Vector((s*.268,-.430,.432));wrist=Vector((s*.290,-.602,.161))
    region='fore_upper.'+side
    o=union('Foreleg_Upper.'+side,[ell('Sculpt_Deltoid',shoulder,(.145,.192,.192),muscle,region,32,22),capsule('Sculpt_ForeUpper',shoulder,elbow,.088,muscle,region,.101),ell('Sculpt_Elbow',elbow,(.087,.096,.089),muscle,region,28,18)],.0049,.31,region);drivers[region]=[o];pivots[region]=tuple(shoulder)
    region='fore_lower.'+side
    o=union('Foreleg_Lower.'+side,[capsule('Sculpt_Forearm',elbow,wrist,.057,muscle,region,.064),ell('Sculpt_ForearmMuscle',elbow.lerp(wrist,.33),(.072,.085,.118),muscle,region,28,20)],.0042,.33,region);drivers[region]=[o];pivots[region]=tuple(elbow)
    pivots['fore_paw.'+side]=tuple(wrist);region='fore_paw.'+side;C=Vector((s*.290,-.681,.086))
    bits=[ell('Sculpt_ForePaw',C,(.131,.139,.077),muscle,region,30,20)]
    for dx in [-.078,-.026,.026,.078]:bits.append(ell('Sculpt_ForeToe',tuple(C+Vector((dx,-.091,-.014))),(.041,.065,.050),muscle,region,24,16))
    o=union('Forepaw_PadAndFourToes.'+side,bits,.0038,.31,region);drivers[region]=[o]
    for j,dx in enumerate([-.078,-.026,.026,.078],1):
        p=C+Vector((dx,-.128,.006));sweep('Forepaw_Claw%d.%s'%(j,side),[tuple(p),tuple(p+Vector((0,-.044,-.017))),tuple(p+Vector((0,-.059,-.062)))],[.022,.019,.0007],enamel,region,16,7)
    hip=Vector((s*.216,.486,.657));knee=Vector((s*.242,.351,.401));hock=Vector((s*.260,.608,.220));ankle=Vector((s*.263,.524,.113))
    region='hind_upper.'+side
    o=union('Hindleg_Thigh.'+side,[ell('Sculpt_Haunch',hip,(.147,.203,.198),muscle,region,32,22),capsule('Sculpt_Thigh',hip,knee,.095,muscle,region,.109),ell('Sculpt_Knee',knee,(.080,.088,.087),muscle,region,26,18)],.0048,.31,region);drivers[region]=[o];pivots[region]=tuple(hip)
    region='hind_lower.'+side
    o=union('Hindleg_HockAndShin.'+side,[capsule('Sculpt_HindShin',knee,hock,.055,muscle,region),ell('Sculpt_Hock',hock,(.057,.064,.065),muscle,region,26,18),capsule('Sculpt_HindAnkle',hock,ankle,.043,muscle,region)],.0039,.34,region);drivers[region]=[o];pivots[region]=tuple(knee)
    region='hind_paw.'+side;pivots[region]=tuple(ankle);C=Vector((s*.267,.443,.078))
    bits=[ell('Sculpt_HindPaw',C,(.119,.123,.068),muscle,region,30,20)]
    for dx in [-.070,-.023,.023,.070]:bits.append(ell('Sculpt_HindToe',tuple(C+Vector((dx,-.078,-.011))),(.037,.062,.045),muscle,region,24,16))
    o=union('Hindpaw_PadAndFourToes.'+side,bits,.0037,.31,region);drivers[region]=[o]
    for j,dx in enumerate([-.070,-.023,.023,.070],1):
        p=C+Vector((dx,-.114,.005));sweep('Hindpaw_Claw%d.%s'%(j,side),[tuple(p),tuple(p+Vector((0,-.039,-.014))),tuple(p+Vector((0,-.053,-.055)))],[.020,.017,.0007],enamel,region,16,7)

# Only the spine has bone blades; the long thin tail is unarmored, as in the art.
for j,(y,z,size) in enumerate([(-.360,.934,.148),(-.178,.940,.146),(.015,.925,.131),(.209,.879,.116),(.398,.834,.099),(.573,.799,.080)],1):
    blade('Spine_Dorsal%02d'%j,[(0,y-.025,z-.025),(0,y+.014,z+size*.65),(0,y+.092,z+size),(0,y+.163,z+size*.91)],[size*.36,size*.31,size*.16,.0007],ivory,'body',.50)
tail_points=[(0,.685,.659),(0,.958,.686),(0,1.217,.823),(0,1.411,1.053),(0,1.378,1.279),(0,1.191,1.417),(0,.989,1.376),(0,.902,1.236),(0,.946,1.141),(0,1.044,1.149)]
tail_radii=[.066,.062,.056,.046,.038,.033,.030,.026,.020,.008]
tail=sweep('Tail_LongCurledBody',tail_points,tail_radii,muscle,'tail',24,9);drivers['tail']=[tail];pivots['tail']=tuple(tail_points[0])
ell('Tail_RoundedTip',tail_points[-1],(.009,.010,.009),muscle,'tail',20,14)
