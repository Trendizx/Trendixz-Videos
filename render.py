import bpy, os, json, textwrap, math

raw = os.environ.get("GUION_JSON", "{}")
guion = raw
for _ in range(3):
    if isinstance(guion, str):
        try:
            guion = json.loads(guion)
        except Exception:
            guion = {"titulo": guion, "escenas": []}
            break
    else:
        break
print("GUION:", guion)

titulo = str(guion.get("titulo", "Trendixz"))
escenas = guion.get("escenas", []) or [{"texto": titulo, "duracion": 3}]

def campo(e, *ks):
    if isinstance(e, dict):
        for k in ks:
            if e.get(k):
                return str(e[k])
    return ""

def dur_de(e):
    if isinstance(e, dict):
        for k in ("duracion", "segundos", "duration", "tiempo"):
            if e.get(k):
                try:
                    return max(1.5, min(8.0, float(e[k])))
                except Exception:
                    pass
    return 3.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'FLAT'
scene.display.shading.color_type = 'MATERIAL'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(os.getcwd(), "output", "frame_")

bpy.ops.object.camera_add(location=(0, -12, 0), rotation=(1.5708, 0, 0))
cam = bpy.context.active_object
scene.camera = cam

colores = [(0.05,0.05,0.2,1),(0.2,0.05,0.25,1),(0.02,0.15,0.15,1),(0.25,0.1,0.02,1),(0.1,0.02,0.2,1)]

def mat(color):
    m = bpy.data.materials.new("m")
    m.diffuse_color = color
    return m

def ocultar(objs, ini, fin):
    for o in objs:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=ini - 1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=ini)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=fin + 1)

bloques = [({"texto": titulo}, 2.5)] + [(e, dur_de(e)) for e in escenas]
frame = 1
for idx, (e, dur) in enumerate(bloques):
    frames = int(dur * 30)
    ini, fin = frame, frame + frames - 1
    objs = []

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 2, 0), rotation=(1.5708, 0, 0))
    fondo = bpy.context.active_object
    fondo.data.materials.append(mat(colores[idx % len(colores)]))
    objs.append(fondo)

    # personaje: cuerpo + cabeza, dentro de un empty que se mueve
    bpy.ops.object.empty_add(location=(-2.2, 0, -1.2))
    pers = bpy.context.active_object
    bpy.ops.mesh.primitive_cube_add(size=1.1, location=(0, 0, 0))
    cuerpo = bpy.context.active_object
    cuerpo.data.materials.append(mat((0.9, 0.5, 0.1, 1)))
    cuerpo.parent = pers
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, 0, 1.0))
    cabeza = bpy.context.active_object
    cabeza.data.materials.append(mat((1, 0.85, 0.6, 1)))
    cabeza.parent = pers
    objs += [pers, cuerpo, cabeza]

    # objeto girando a la derecha
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.2, location=(2.0, 0, 0.2))
    objeto = bpy.context.active_object
    objeto.data.materials.append(mat((0.1, 0.8, 0.9, 1)))
    objs.append(objeto)

    # texto arriba
    txt = campo(e, "texto", "narracion", "descripcion") or titulo
    lineas = textwrap.wrap(txt, width=20)[:4]
    for i, linea in enumerate(lineas):
        bpy.ops.object.text_add(location=(0, 0, 3.4 - i * 0.62))
        o = bpy.context.active_object
        o.data.body = linea
        o.data.align_x = 'CENTER'
        o.data.size = 0.45
        o.data.materials.append(mat((1, 1, 1, 1)))
        objs.append(o)

    # animacion: personaje cruza botando, objeto gira y flota
    for f in range(ini, fin + 1, 5):
        t = (f - ini) / max(1, frames - 1)
        pers.location = (-2.2 + 4.4 * t, 0, -1.2 + abs(math.sin(t * math.pi * 4)) * 0.7)
        pers.rotation_euler = (0, 0, math.sin(t * math.pi * 4) * 0.15)
        pers.keyframe_insert("location", frame=f)
        pers.keyframe_insert("rotation_euler", frame=f)
        objeto.rotation_euler = (t * 6.28, t * 3.14, 0)
        objeto.location = (2.0, 0, 0.2 + math.sin(t * math.pi * 2) * 0.4)
        objeto.keyframe_insert("rotation_euler", frame=f)
        objeto.keyframe_insert("location", frame=f)

    ocultar(objs, ini, fin)
    frame = fin + 1

# camara: zoom suave durante todo el video
cam.location = (0, -12, 0)
cam.keyframe_insert("location", frame=1)
cam.location = (0, -10, 0)
cam.keyframe_insert("location", frame=frame - 1)

scene.frame_start = 1
scene.frame_end = frame - 1
os.makedirs("output", exist_ok=True)
bpy.ops.render.render(animation=True)
print("OK frames:", scene.frame_end)
