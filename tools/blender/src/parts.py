# ============================================================================
#  People kit: loose faces, hairstyles and outfits that all fit one skeleton
# ============================================================================
KIT_HEIGHT = 1.80
KIT_LOOK = dict(tone=(.300, .235, .200), warm=(.32, .20, .17), cool=(.25, .20, .19), lip=(.29, .19, .17), age=.25, hair=(.10, .085, .078), scalp=.80, brow=.6, blush=.3)      # the plain wearer
KIT_IRIS = ((.05, .05, .05), (.20, .20, .20))
_finish_one = finish


def kit_person(face=None):
    """The body everybody in the kit shares, with one of the kit's faces on it. -> (person, joints for the rig)"""
    P = Person(HUMAN_BASE, HUMAN_SHAPE, (HUMAN_FACES, face) if face else None)
    S, fit = wear_body(P)
    return P, fit


def bust_cut(ob, y=.006, low=1.462):
    """End the neck in a clean point under any collar: slice it with a cone, like a sculptor's bust."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n = 28
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        if k == n:
            co, no = vec(0, 0, low), vec(0, 0, -1)
        else:
            d = vec(math.cos(a), math.sin(a), 0)
            co, no = vec(0, y, 1.500) + d * (.104 if abs(d[0]) > .5 else .100), unit(d - vec(0, 0, .80))
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=Vector(co), plane_no=Vector(no), clear_outer=True, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def kit_rig(name, P, fit, objects):
    """Bring the pieces to real size and stand the shared skeleton in them."""
    for o in objects:
        if "cid" in o.data.attributes:
            o.data.attributes.remove(o.data.attributes["cid"])
    J, ex = scale_up(objects, soldier_joints(**fit), face_bones(P), KIT_HEIGHT / 1.85)
    return make_rig(name, J, ex)


def in_a_row(pack, step=.34, per=8, down=.46):
    """Only for looking at them: side by side instead of all in one place."""
    for i, r in enumerate(pack.values()):
        n = min(per, len(pack) - i // per * per)
        at = ((i % per - (n - 1) / 2) * step, 0, -(i // per) * down)
        for o in [r["rig"]] if r.get("rig") and r.get("bound") else r["parts"]:
            o.location = at


def only_clothes(D, height=KIT_HEIGHT, whole=()):
    """Like Dresser.done(), but the wearer stays behind: just the clothes, on the skeleton all kit people share."""
    k = D.K.build("Hang", D.mats) if D.K.v else {}
    if k:
        k["skirt"] = .96
    b = [D.X.build("Kit", D.mats), D.B.build("Boots", D.mats)] + ([k] if k else []) + list(getattr(D, "built", []))
    for o in D.skins:
        discard(o)
    return ready_person(D.who, height / 1.85, D.P, D.look, [], b, D.garments, D.mats, D.fit, extra=D.extra, whole=whole)


def finish(R, out_dir, tex):
    """Every piece of the kit becomes a file of its own."""
    if "pack" not in R:
        return _finish_one(R, out_dir, tex)
    pack = R["pack"]
    for r in pack.values():
        for o in r["parts"]:
            o.location = (0, 0, 0)
    for n, r in pack.items():                                            # they all stand on the same spot: bake each one alone, or they shade each other
        for k, q in pack.items():
            for o in q["parts"]:
                o.hide_render = k != n
        r["parts"] = _finish_one(r, os.path.join(out_dir, n), tex)
        r["bound"] = True
    for r in pack.values():
        for o in r["parts"]:
            o.hide_render = False
    in_a_row(pack, R.get("step", .34), R.get("per", 8))
    return [o for r in pack.values() for o in r["parts"]]
