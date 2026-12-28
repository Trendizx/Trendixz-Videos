import bpy, os, json, textwrap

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
escenas = guion.get("escenas", [])
if not escenas:
    escenas = [{"texto": titulo, "duracion": 3}]

def texto_de(e):
    if isinstance(e, str):
        return e
    for k in ("texto", "narracion", "voz", "descripcion", "contenido", "titulo"):
        if e.get(k):
            return str(e[k])
    return " ".join(str(v) for v in e.values())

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
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.fps = 24
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(os.getcwd(), "output", "frame_")

bpy.ops.object.camera_add(location=(0, -12, 0), rotation=(1.5708, 0, 0))
scene.camera = bpy.context.active_object
bpy.ops.object.light_add(type='SUN', location=(0, -5, 5))

colores = [(0.05,0.05,0.2,1),(0.2,0.05,0.25,1),(0.02,0.15,0.15,1),(0.25,0.1,0.02,1),(0.1,0.02,0.2,1)]

def fondo(color):
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 2, 0), rotation=(1.5708, 0, 0))
    p = bpy.context.active_object
    m = bpy.data.materials.new("f")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = color
    p.data.materials.append(m)
    return p

def texto_obj(lineas, size=0.55):
    objs = []
    alto = len(lineas) * size * 1.35
    for i, linea in enumerate(lineas):
        bpy.ops.object.text_add(location=(0, 0, alto/2 - i*size*1.35))
        o = bpy.context.active_object
        o.data.body = linea
        o.data.align_x = 'CENTER'
        o.data.align_y = 'CENTER'
        o.data.size = size
        m = bpy.data.materials.new("t")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (1,1,1,1)
        o.data.materials.append(m)
        objs.append(o)
    return objs

bloques = [(titulo, 2.5)] + [(texto_de(e), dur_de(e)) for e in escenas]
frame = 1
for idx, (txt, dur) in enumerate(bloques):
    frames = int(dur * 24)
    lineas = textwrap.wrap(txt, width=16)[:7] or [""]
    objs = [fondo(colores[idx % len(colores)])] + texto_obj(lineas, 0.7 if idx == 0 else 0.55)
    for o in objs:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=frame - 1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=frame)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=frame + frames)
    frame += frames

scene.frame_start = 1
scene.frame_end = frame - 1
os.makedirs("output", exist_ok=True)
bpy.ops.render.render(animation=True)
print("OK frames:", scene.frame_end)
