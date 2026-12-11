root=bpy.data.objects.new('SoulCat_Model_Root',None);asset.objects.link(root);root.empty_display_type='PLAIN_AXES';root.empty_display_size=.13
root['asset']='Soul Cat';root['units']='meters';root['forward']='-Y';root['rig_status']='Unrigged, separately named model components';root['toes_per_paw']=4
bpy.context.view_layer.update();ground=min((o.matrix_world@v.co).z for o in parts for v in o.data.vertices)
for o in parts:o.matrix_world=Matrix.Translation((0,0,-ground))@o.matrix_world
for key,p in list(pivots.items()):pivots[key]=[p[0],p[1],p[2]-ground]
bpy.context.view_layer.update();hinge=Vector(pivots['jaw']);jaw.data.transform(Matrix.Translation(-hinge)@jaw.matrix_world);jaw.matrix_world=Matrix.Translation(hinge)
headroot=bpy.data.objects.new('Head_Assembly',None);asset.objects.link(headroot);headroot.parent=root;headroot.location=pivots['head'];headroot.empty_display_size=.08
def parent_keep(o,p):
    mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw
bpy.context.view_layer.update();parent_keep(jaw,headroot);jaw['hinge_axis']='Local X';jaw['rest_pose']='Open jaw; local X +15 degrees opens farther; Alt+R resets.'
groups={}
for o in parts:
    region=o.get('animation_bone','body');o['anatomical_region']=region
    if 'animation_bone' in o:del o['animation_bone']
    label='Head, ears and crown' if region=='head' else 'Movable lower jaw' if region=='jaw' else region
    if label not in groups:
        c=bpy.data.collections.new(label);asset.children.link(c);groups[label]=c
    for c in list(o.users_collection):c.objects.unlink(o)
    groups[label].objects.link(o)
    if o!=jaw:parent_keep(o,jaw if region=='jaw' else headroot if region=='head' else root)
    uv(o)
bpy.context.view_layer.update();rest=jaw.matrix_basis.copy();pt=tongue.matrix_world@tongue.data.vertices[-1].co;hm=skull.matrix_world.copy()
jaw.matrix_basis=rest@Matrix.Rotation(math.radians(15),4,'X');bpy.context.view_layer.update();assert (tongue.matrix_world@tongue.data.vertices[-1].co-pt).length>.04
assert max(abs(skull.matrix_world[i][j]-hm[i][j]) for i in range(4) for j in range(4))<1e-7
jaw.matrix_basis=rest;bpy.context.view_layer.update()
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
world=bpy.data.worlds.new('Soul Cat studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.17,.22,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
fm=material('Studio | neutral plum gray',(.085,.078,.093),.90);bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001));floor=bpy.context.object;floor.name='Studio_Floor';floor.data.materials.append(fm)
for c in list(floor.users_collection):c.objects.unlink(floor)
studio.objects.link(floor)
def light(name,p,power,color,size):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
light('Key | warm softbox',(-3,-4,4),750,(1,.88,.76),4)
light('Fill | cool softbox',(3,-2,3),400,(.69,.77,1),3)
light('Rim | warm edge',(1,4,4),600,(1,.50,.34),3)
cd=bpy.data.cameras.new('SoulCat_PreviewCamera');cam=bpy.data.objects.new('SoulCat_PreviewCamera',cd);studio.objects.link(cam);scene.camera=cam
target=Vector((0,.12,.73));cam.location=target+Vector((-5.5,-4.3,2.1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO';cd.ortho_scale=3.02
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=True;scene.render.resolution_x=1700;scene.render.resolution_y=1150;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.30
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_distance=3.1;area.spaces.active.region_3d.view_location=target;area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion();area.spaces.active.shading.type='MATERIAL'
for o in studio.objects:o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT');skull.select_set(True);bpy.context.view_layer.objects.active=skull
manifest={'asset':'Soul Cat','rigged':False,'pose':'Low feline stalking stance matching the approved concept','reference':'Approved_Reference.png','full_resolution_reference':'Concept_FullResolution.png','coordinates':'Z up, front -Y, meters','floor_alignment_shift_m':ground,'pivots_m':pivots,'jaw_hinge_world_m':list(jaw.matrix_world.translation),'jaw_motion_test_passed':True,'toes_per_paw':4,'cuff_projection_checks':cuff_coverage,'lava_projection_checks':lava_coverage,'components':[{'name':o.name,'region':o['anatomical_region']} for o in parts]}
manifest['dental_refinement']='Premolars seated beneath maxilla'
(OUT/'model_manifest.json').write_text(json.dumps(manifest,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Soul_Cat.blend'))
scene.render.filepath=str(OUT/'Soul_Cat_ThreeQuarter.png');bpy.ops.render.render(write_still=True)
print('SOUL_CAT_BUILD_COMPLETE',len(parts),'named meshes',flush=True)
