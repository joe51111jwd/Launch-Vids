"""Twin house keys for KLIK-04. Local lengths are in centimetres."""
from math import pi, radians, sin, cos, sqrt
import bpy
from mathutils import Vector

_TAU = 2.0 * pi


def _object(name, data, parent=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    if data is None:
        obj.empty_display_type = 'PLAIN_AXES'
        obj.empty_display_size = .19
    return obj


def _mesh(name, verts, faces, material, parent):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = _object(name, me, parent)
    if material:
        me.materials.append(material)
    return obj


def _metal(name, rgb, rough=.25, brush=False):
    mat = bpy.data.materials.new('Keys | ' + name)
    mat.diffuse_color = (*rgb, 1.)
    mat.metallic = 1
    mat.roughness = rough
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.)
    bsdf.inputs['Metallic'].default_value = 1.
    bsdf.inputs['Roughness'].default_value = rough
    if brush:
        # Directional, tight rolled-metal striations. Matte variation only.
        tex = tree.nodes.new('ShaderNodeTexCoord')
        tex.location = (-910, 80)
        stretch = tree.nodes.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1., 22., 12.)
        stretch.location = (-705, 80)
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 10.
        noise.inputs['Detail'].default_value = 2.
        noise.location = (-500, 80)
        spread = tree.nodes.new('ShaderNodeMapRange')
        spread.location = (-300, 80)
        spread.inputs['To Min'].default_value = rough - .13
        spread.inputs['To Max'].default_value = rough + .13
        tree.links.new(tex.outputs['Object'], stretch.inputs[0])
        tree.links.new(stretch.outputs[0], noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'], spread.inputs[0])
        tree.links.new(spread.outputs[0], bsdf.inputs['Roughness'])
        bsdf.inputs['Anisotropic'].default_value = .33
        bsdf.inputs['Anisotropic Rotation'].default_value = .25
    return mat


def _prism(name, outline, bottom, top, material=None, parent=None):
    # Closed counterclockwise XY polygon, with outward normals.
    pts = list(outline)
    n = len(pts)
    if sum(x * pts[(i+1)%n][1] - y * pts[(i+1)%n][0]
           for i, (x,y) in enumerate(pts)) < 0.:
        pts.reverse()
    verts = [(x,y,z) for z in (bottom,top) for x,y in pts]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    return _mesh(name, verts, faces, material, parent)


def _rim(o, width, seg=3):
    bevel = o.modifiers.new('Coined bevel', 'BEVEL')
    bevel.width = width
    bevel.segments = seg
    bevel.limit_method = 'ANGLE'
    bevel.angle_limit = .45
    bevel.harden_normals = True
    bevel.use_clamp_overlap = False
    norm = o.modifiers.new('Flat faces', 'WEIGHTED_NORMAL')
    norm.keep_sharp = True


def _ring(parent, metal):
    """One unbroken double helix. A flattened round section and a visible split."""
    obj = _object('RING | split coil', None, parent)
    obj.location = (4.55, 2.15, 0.)
    obj.rotation_euler.x = radians(-12.)
    verts, faces = [], []
    n, m = 216, 12
    # The winding is exact at 180 degrees, where it meets the eyelet.
    for i in range(n+1):
        t = i/n
        a = radians(121 + 706*t)
        # Center the pair of turns in the eyelet and in the nickel bow.
        z = (.192 * (t - .5) + .031 * (.5-.5*cos(a))**4
             - .019 * (.5+.5*cos(a))**4)
        size = min(1., .86 + .14*min(i, n-i))
        for j in range(m):
            b = _TAU*j/m
            # Softly squared spring wire, broad glints along each flat.
            x = cos(b) / sqrt(max(abs(cos(b)), 1.e-8))
            y = sin(b) / sqrt(max(abs(sin(b)), 1.e-8))
            r = 1.35 + .077*x*size
            verts.append((r*cos(a), r*sin(a), z + .045*y*size))
        if i < n:
            for j in range(m):
                k = i*m+j
                l = i*m+(j+1)%m
                faces.append((k,k+m,l+m,l))
    faces.extend((tuple(range(m)), tuple(reversed(range(n*m, (n+1)*m)))))
    wire = _mesh('Double split | polished stainless', verts, faces, metal, obj)
    for poly in wire.data.polygons:
        poly.use_smooth = poly.loop_total == 4
    return obj


def _subtract(solid, tool):
    mod = solid.modifiers.new('Mill', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = tool
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = solid.evaluated_get(graph)
    result = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
    solid.modifiers.remove(mod)
    old = solid.data
    solid.data = result
    bpy.data.meshes.remove(old)
    bpy.data.meshes.remove(tool.data, do_unlink=True)


def _channel(start, y, radius):
    points = [(5.05, y+radius)]
    for j in range(9):
        a = pi/2 + pi*j/8
        points.append((start+radius*cos(a), y+radius*sin(a)))
    return points + [(5.05,y-radius)]


def _relief(name, shape, height, metal, parent, fillet=.009):
    detail = _prism(name, shape, .092, height, metal, parent)
    _rim(detail, fillet, 2)


def _lip(name, path, width, metal, parent):
    """Coined ridge wrapping a bow, with a shallow rounded shoulder."""
    v, f = [], []
    n = len(path)
    for i, (x,y) in enumerate(path):
        dx = path[(i+1)%n][0] - path[(i-1)%n][0]
        dy = path[(i+1)%n][1] - path[(i-1)%n][1]
        s = width / max(sqrt(dx*dx+dy*dy), .0001)
        for t, z in ((-1., .097), (-.8, .126), (-.35, .135),
                     (.35, .135), (.8, .126), (1., .097)):
            v.append((x-dy*s*t,y+dx*s*t,z))
        for j in range(5):
            a, b = i*6+j, ((i+1)%n)*6+j
            f.append((a,b,b+1,a+1))
    obj = _mesh(name, v, f, metal, parent)
    for poly in obj.data.polygons:
        poly.use_smooth = True


def _silver_details(parent, metal, enamel):
    # An inset house stamp belongs to the keys rather than the device.
    _lip('Octagonal raised edge', [(-.45, -.54), (-.45, .54), (-.125, .89),
         (1.045,.89), (1.372,.54), (1.372,-.54), (1.045,-.89), (-.125,-.89)],
         .044, metal, parent)
    _relief('Hallmark | roof', [(.46,-.035), (.46,.105), (.832,.441), (1.204,.105),
            (1.204,-.035), (.832,.285)], .115, enamel, parent, .004)
    _relief('Hallmark | home', [(.57,-.293), (.57,-.018), (.832,.205), (1.094,-.018),
            (1.094,-.293), (.908,-.293), (.908,-.085), (.757,-.085), (.757,-.293)],
            .115, enamel, parent, .004)
    for y in (-.68,.68):
        _relief('Shoulder rib', [(-.08,y-.044), (1.015,y-.044), (1.015,y+.044),
                                 (-.08,y+.044)], .145, metal, parent, .018)


def _brass_details(parent, metal):
    path = [(.437+.899*cos(i*_TAU/56), .899*sin(i*_TAU/56)) for i in range(56)]
    _lip('Circular raised edge', path, .045, metal, parent)
    # Three stepped ribs like a small sound meter.
    for i, h in enumerate((.324, .547, .402)):
        x = .515 + .223*i
        _relief('Level %02d' % (i+1), [(x-.065,-h), (x+.065,-h),
                (x+.065,h), (x-.065,h)], .151, metal, parent, .023)


def _key(parent, silver, alloy, enamel):
    if silver:
        pivot = _object('KEY | satin nickel', None, parent)
        phi, twist, yaw = 3., 35., -16.
        profile = [(-.55,-.57), (-.55,.57), (-.16,.99), (1.085,.99),
                   (1.48,.567), (1.48,.47), (1.73,.47), (1.73,.396)]
        tail = [(1.73,-.443), (1.73,-.523), (1.48,-.523),
                (1.085,-.99), (-.16,-.99)]
        teeth = [(1.97,.396), (2.15,.207), (2.24,.207), (2.421,.396),
                 (2.62,.396), (2.69,.311), (2.79,.311), (2.87,.396),
                 (2.966,.396), (3.22,.124), (3.31,.124), (3.55,.396),
                 (3.64,.396), (3.79,.247), (3.9,.247), (4.04,.396),
                 (4.245,.396), (4.42,.189), (4.49,.189), (4.8,-.115),
                 (4.8,-.22), (4.575,-.443)]
    else:
        pivot = _object('KEY | warm brass', None, parent)
        phi, twist, yaw = -69., 39., -64.
        profile = [(.437+1.002*cos(radians(330-i*5)), 1.002*sin(radians(330-i*5)))
                   for i in range(61)]
        profile += [(1.63,.501), (1.63,.405)]
        tail = [(1.63,-.443), (1.63,-.501)]
        teeth = [(1.878,.405), (2.10,.157), (2.22,.157), (2.486,.405),
                 (2.58,.405), (2.789,.212), (2.91,.212), (3.094,.405),
                 (3.39,.405), (3.50,.284), (3.61,.284), (3.705,.405),
                 (3.791,.405), (4.017,.162), (4.142,.162), (4.28,.332),
                 (4.35,.332), (4.73,-.073), (4.73,-.193), (4.43,-.443)]
    # Cut in object space first, then transform the finished blank.
    key = _prism('Milled blank', profile + teeth + tail, -.105, .105, alloy)
    hole = [(.364*cos(i*_TAU/48), .364*sin(i*_TAU/48)) for i in range(48)]
    _subtract(key, _prism('Drill', hole, -.3, .3))
    _subtract(key, _prism('Ward A', _channel(1.62, -.038, .076), .047, .2))
    _subtract(key, _prism('Ward B', _channel(1.79, -.282, .043), .053, .2))
    _subtract(key, _prism('Ward C', _channel(1.66, -.164, .069), -.2, -.045))
    _rim(key, .016, 3)
    key.parent = pivot
    if silver:
        _silver_details(pivot, alloy, enamel)
    else:
        _brass_details(pivot, alloy)
    a, tilt = radians(phi), radians(-12.)
    pivot.location = (4.55+1.35*cos(a), 2.15+1.35*sin(a)*cos(tilt), 1.35*sin(a)*sin(tilt))
    pivot.rotation_euler = (radians(twist), 0., radians(yaw))
    return pivot


def build_keys(parent):
    """Attach animated pivots to parent. Return (ring, silver, brass), in that order."""
    chrome = _metal('Mirror steel', (.78,.81,.87), .158)
    silver = _metal('Rolled nickel', (.795,.823,.877), .284, True)
    brass = _metal('Warm brass', (.91,.527,.176), .302, True)
    enamel = _metal('Graphite stamp', (.035,.043,.053), .35)
    return (_ring(parent, chrome), _key(parent, True, silver, enamel),
            _key(parent, False, brass, enamel))
