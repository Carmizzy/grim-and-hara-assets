bits=[ell('Sculpt_Chest',(0,.004,.776),(.156,.117,.146),skin,'body',36,24),ell('Sculpt_Waist',(0,.025,.644),(.112,.095,.145),skin,'body',32,22),ell('Sculpt_UpperBack',(0,.056,.843),(.142,.113,.110),skin,'body',32,22),ell('Sculpt_Neck',(0,-.040,.916),(.084,.088,.114),skin,'body',32,22)]
for s in [-1,1]:
    bits.append(ell('Sculpt_Pectoral',(s*.069,-.092,.797),(.078,.040,.055),skin,'body',30,20))
    for z in [.645,.690,.734]:bits.append(ell('Sculpt_Abdominal',(s*.039,-.088,z),(.043,.024,.023),skin,'body',26,18))
torso=union('Body_TorsoAndNeck',bits,.0043,.32,'body');drivers['body']=[torso];pivots['body']=(0,.025,.68)
hips=ell('Body_Pelvis',(0,.044,.494),(.139,.111,.104),skin,'pelvis',36,24);drivers['pelvis']=[hips];pivots['pelvis']=(0,.044,.494)
for side,s in [('L',1),('R',-1)]:
    shoulder=Vector((s*.156,.005,.828))
    elbow=Vector((.302,.018,.730)) if s>0 else Vector((-.278,.028,.602))
    wrist=Vector((.389,-.055,.830)) if s>0 else Vector((-.355,-.017,.414))
    hand=Vector((.460,-.108,.906)) if s>0 else Vector((-.400,-.061,.310))
    region='upper_arm.'+side
    objects=[ell('Sculpt_Deltoid',shoulder,(.075,.077,.083),muscle,region,32,22),capsule('Sculpt_UpperArm',shoulder,elbow,.049,muscle,region,.054)]
    o=union('Arm_Upper.'+side,objects,.0037,.34,region);drivers[region]=[o];pivots[region]=tuple(shoulder)
    region='forearm.'+side
    fore=capsule('Sculpt_Forearm',elbow,wrist,.037,muscle,region,.043);bulge=ell('Sculpt_ForearmMuscle',elbow.lerp(wrist,.30),(.047,.045,.059),muscle,region,28,20)
    o=union('Arm_Forearm.'+side,[fore,bulge],.0033,.35,region);drivers[region]=[o];pivots[region]=tuple(elbow)
    pivots['hand.'+side]=tuple(wrist)
    # Local Z points back to the wrist. Local -Z extends the fingers.
    Z=(wrist-hand).normalized();X=Vector((0,1,0)).cross(Z).normalized();Y=Z.cross(X).normalized()
    basis=Matrix((X,Y,Z)).transposed();created=[];region='hand.'+side
    palm=ell('Hand_Palm.'+side,(0,0,0),(.064,.036,.072),muscle,region,32,22);created.append(palm)
    created.append(capsule('Hand_WristBridge.'+side,(0,0,.043),(0,0,.123),.027,muscle,region))
    definitions=[
      ('Index',[(-.042,0,-.029),(-.062,-.010,-.093),(-.070,-.024,-.151),(-.062,-.041,-.179)],[.018,.017,.013,.009],[(-.069,-.028,-.149),(-.058,-.057,-.201),(-.029,-.072,-.221)]),
      ('Middle',[(0,0,-.043),(-.003,-.010,-.118),(.003,-.026,-.178),(.019,-.043,-.202)],[.020,.018,.014,.009],[(.004,-.030,-.179),(.022,-.060,-.226),(.054,-.077,-.235)]),
      ('Outer',[(.040,.001,-.024),(.062,-.009,-.087),(.069,-.023,-.141),(.060,-.039,-.169)],[.018,.016,.013,.008],[(.067,-.027,-.140),(.057,-.055,-.192),(.029,-.072,-.210)]),
      ('Thumb',[(.049,0,.032),(.098,-.005,.001),(.110,-.026,-.041),(.095,-.042,-.069)],[.022,.022,.017,.010],[(.106,-.030,-.045),(.100,-.061,-.087),(.073,-.077,-.107)]),
    ]
    for label,points,radii,claw in definitions:
        finger=sweep('Hand_'+label+'.'+side,points,radii,muscle,region,16,7);finger['digit']=label
        claw[0]=points[-2];nail=sweep('Claw_'+label+'.'+side,claw,[radii[-2]*.76,.012,.0007],enamel,region,16,7);nail['digit']=label;created.extend([finger,nail])
    for obj in created:
        mw=obj.matrix_world.copy()
        for v in obj.data.vertices:
            p=mw@v.co;p.x*=-s;v.co=hand+basis@p
        obj.matrix_world=Matrix.Identity(4);normalfix(obj)
    # A single curved bone spur emerges above each wrapped forearm.
    blade('Arm_ElbowSpur.'+side,[tuple(elbow+Vector((s*.030,.005,.016))),tuple(elbow+Vector((s*.078,.012,.073))),tuple(elbow+Vector((s*.101,.025,.121)))],[.027,.022,.0007],ivory,'forearm.'+side,.72)

    hip=Vector((s*.108,.047,.488));knee=Vector((.324,-.025,.449)) if s>0 else Vector((-.252,-.003,.286));ankle=Vector((.290,.049,.107)) if s>0 else Vector((-.280,.030,.103));foot=Vector((.325,-.070,.072)) if s>0 else Vector((-.307,-.068,.072))
    region='thigh.'+side
    a=capsule('Sculpt_Thigh',hip,knee,.070,muscle,region,.081);b=ell('Sculpt_Quadriceps',hip.lerp(knee,.59),(.078,.078,.086),muscle,region,30,20);o=union('Leg_Thigh.'+side,[a,b],.0040,.34,region);drivers[region]=[o];pivots[region]=tuple(hip)
    region='shin.'+side
    a=capsule('Sculpt_Shin',knee,ankle,.037,muscle,region);b=ell('Sculpt_Calf',knee.lerp(ankle,.30),(.043,.050,.069),muscle,region,28,20);o=union('Leg_Shin.'+side,[a,b],.0034,.37,region);drivers[region]=[o];pivots[region]=tuple(knee)
    region='foot.'+side;pivots[region]=tuple(ankle)
    toes=[ell('Sculpt_Foot',foot,(.098,.111,.066),muscle,region,30,20)]
    for dx in [-.062,0,.062]:toes.append(ell('Sculpt_Toe',tuple(foot+Vector((dx,-.075,-.012))),(.041,.070,.045),muscle,region,26,18))
    o=union('Foot_PadAndToes.'+side,toes,.0033,.36,region);drivers[region]=[o]
    for j,dx in enumerate([-.062,0,.062],1):
        C=foot+Vector((dx,-.117,.007));sweep('Foot_Claw%d.%s'%(j,side),[tuple(C),tuple(C+Vector((0,-.041,-.022))),tuple(C+Vector((0,-.054,-.065)))],[.026,.020,.0007],enamel,region,16,7)

for side,s in [('L',1),('R',-1)]:
    blade('Body_ShoulderMane.'+side,[(s*.115,.077,.855),(s*.197,.107,.899),(s*.239,.142,.925)],[.039,.026,.0007],crownmat,'body',.95)
blade('Body_NeckMane',[(0,.105,.880),(0,.157,.947),(0,.204,.963)],[.046,.032,.0007],crownmat,'body',.62)
