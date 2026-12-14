"""웹툰용 프로브/스틸 렌더 — engine.py 의 Stage/컷 포즈를 그대로 써서
지정한 (컷, 컷 안 시각 t) 마다 캐릭터 머리·입·얼굴 박스·몸 박스를 화면 좌표(0..1, 위=0)로 투영한다.
render=1 이면 같은 시각의 스틸도 렌더한다 (블렌더 프로세스 1개, 순차).

    python webtoon_probe.py -- job=/path/job.json
job.json = {"ep":1, "shots":[{"key":"p001","cut":"c03","t":2.4}, ...],
            "render":0|1, "pct":50, "samples":16, "fur":0, "out_dir":"...", "probe_json":"..."}
출력: probe_json = {key: {"cut","t","chars":{name:{visible,head,mouth,eyes,face_box,body_box,occluded,depth}}}}
좌표: x 0=왼쪽 1=오른쪽, y 0=위 1=아래 (이미지 좌표). 박스 = [x0,y0,x1,y1].
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E


def _subtree(o):
    out, st = [], [o]
    while st:
        x = st.pop(); out.append(x); st.extend(x.children)
    return out


def main():
    args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
    job = json.load(open(args["job"]))
    ep = int(job["ep"])
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    mod = E.load_episode(ep)
    clock = E.LineClock(ep, getattr(mod, "LINES", f"{E.BUILD}/ep{ep}/lines.json"))
    fur = float(job.get("fur", 0))
    S = E.Stage(ep, fur=fur, setup=getattr(mod, "setup", None), need_larry=getattr(mod, "NEED_LARRY", True),
                biped=getattr(mod, "BIPED", False))
    sc = S.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = int(job.get("samples", 16)); sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
    sc.render.resolution_percentage = int(job.get("pct", 50))
    sc.render.threads_mode = "FIXED"; sc.render.threads = int(job.get("threads", os.cpu_count()))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    A = S.A
    cuts = {c.id: c for c in mod.CUTS}
    probe_path = job["probe_json"]
    res = json.load(open(probe_path)) if os.path.exists(probe_path) else {}
    out_dir = job.get("out_dir")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    names = (("honey", S.honey), ("adele", S.adele), ("larry", S.larry))
    shots = sorted(job["shots"], key=lambda s: (list(cuts).index(s["cut"]), s["t"]))
    cur_light = None
    for sh in shots:
        c = cuts[sh["cut"]]; t = float(sh["t"]); key = sh["key"]
        png = f"{out_dir}/{key}.png" if out_dir else None
        need_render = job.get("render") and png and (job.get("force") or not os.path.exists(png))
        if key in res and not need_render and res[key].get("cut") == c.id and abs(res[key].get("t", -1) - t) < 1e-3:
            continue
        S.set_light(c.light)
        S.reset()
        c.pose(S, t)
        for sp, rig in names:
            if rig is None:
                continue
            amt = S._overrides.get(id(rig), E.mouth(clock, c, sp, t))
            if sp == "larry":
                S.L.larry_talk(rig, amt); continue
            e = S._expr.get(id(rig), {"neutral": 1.0})
            try:
                A.set_expression_mix(rig, e)
            except Exception:
                pass
            (A.honey_talk if sp == "honey" else A.adele_talk)(rig, amt)
            bl = getattr(rig, "_force_blink", None)
            A.blink(rig, 0.0 if bl is None else bl)
        a = S.adele
        a.body.rotation_euler = (a._tilt, a._roll, 0)
        a.body.location.z = a._base_z + a._bob + a._lift
        S.set_cam(c.cam(S, t) if callable(c.cam) else c.cam)
        f = int(round(t * E.FPS))
        sc.frame_set(f + 1)
        bpy.context.view_layer.update()
        cam = S.cam_obj
        dg = bpy.context.evaluated_depsgraph_get()

        def proj(p):
            v = world_to_camera_view(sc, cam, Vector(p))
            return [round(v.x, 4), round(1.0 - v.y, 4), round(v.z, 4)]

        def box(objs):
            xs, ys, zs = [], [], []
            for o in objs:
                if o.type not in ("MESH", "META", "CURVE"):
                    continue
                if (o.matrix_world.translation - Vector(S.OFF)).length < 5:
                    continue
                for corner in o.bound_box:
                    p = proj(o.matrix_world @ Vector(corner))
                    if p[2] <= 0:
                        continue
                    xs.append(p[0]); ys.append(p[1]); zs.append(p[2])
            if not xs:
                return None
            return [round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)]

        chars = {}
        cam_loc = cam.matrix_world.translation.copy()
        for sp, rig in names:
            if rig is None:
                continue
            if (rig.root.matrix_world.translation - Vector(S.OFF)).length < 5:
                continue
            head = rig.head.matrix_world.translation.copy()
            eyes = [e.matrix_world.translation.copy() for e in getattr(rig, "eyes", [])]
            eyec = sum(eyes, Vector()) / len(eyes) if eyes else head
            mo = getattr(rig, "jaw", None) or getattr(rig, "beak_low", None) or rig.head
            mouthp = mo.matrix_world.translation.copy()
            hobjs = _subtree(rig.head)
            if getattr(rig, "head_mesh", None) is not None:
                hobjs += _subtree(rig.head_mesh)
            fb = box(hobjs)
            bb = box(_subtree(rig.root))
            ph, pm, pe = proj(head), proj(mouthp), proj(eyec)
            vis = pe[2] > 0 and -0.05 <= pe[0] <= 1.05 and -0.05 <= pe[1] <= 1.05
            occl = False
            try:
                d = (eyec - cam_loc); dist = d.length
                hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, cam_loc, d.normalized(), distance=dist)
                if hit and (loc - cam_loc).length < dist - 0.12:
                    root = ob
                    while root.parent is not None:
                        root = root.parent
                    occl = root is not rig.root
            except Exception:
                pass
            chars[sp] = dict(visible=bool(vis), head=ph[:2], mouth=pm[:2], eyes=pe[:2], depth=round(pe[2], 3),
                             face_box=fb, body_box=bb, occluded=bool(occl))
        res[key] = dict(cut=c.id, t=t, set=c.set, light=c.light, lens=cam.data.lens, chars=chars)
        json.dump(res, open(probe_path, "w"), ensure_ascii=False, indent=1)
        if need_render:
            sc.render.filepath = png
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[webtoon] {key} {c.id} t={t:.2f} {time.time() - t0:.1f}s", flush=True)
        else:
            print(f"[webtoon] probe {key} {c.id} t={t:.2f}", flush=True)
        for r in S.rigs:
            r._force_blink = None
    json.dump(res, open(probe_path, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
