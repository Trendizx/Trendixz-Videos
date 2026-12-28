
import bpy, math, os
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.mesh.primitive_cube_add(size=2, location=(0,0,1))
cube = bpy.context.active_object
mat = bpy.data.materials.new("Azul")
mat.diffuse_color = (0.1, 0.4, 1, 1)
cube.data.materials.append(mat)
bpy.ops.object.camera_add(location=(0,-8,3), rotation=(math.radians(70),0,0))
bpy.context.scene.camera = bpy.context.active_object
bpy.ops.object.light_add(type='SUN', location=(3,-3,6))
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE_NEXT'
s.render.resolution_x = 540
s.render.resolution_y = 960
s.render.fps = 30
s.frame_start = 1
s.frame_end = 60
os.makedirs("output", exist_ok=True)
s.render.filepath = "output/frame_"
s.render.image_settings.file_format = 'PNG'
for f in range(1, 61):
    s.frame_set(f)
    cube.rotation_euler.z = math.radians(f * 6)
    cube.keyframe_insert(data_path="rotation_euler", frame=f)
bpy.ops.render.render(animation=True)
