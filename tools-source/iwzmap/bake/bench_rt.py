"""Trace bounded samples from a real emit. No lightmap encode, game or full bake.

Run from iwzmap/bake: python bench_rt.py <emit dir> <lights.json>
"""
import argparse
import json
import math
import os
from pathlib import Path
import threading
import time

import cupy as cp
from numba import set_num_threads, get_num_threads
import numpy as np

import lmbake
import rt

LUMA = np.array([0.2126, 0.7152, 0.0722])


def read_sample(emit, cfg, rows):
    w = lmbake.read_world(emit / "world.bin")
    texel = float(cfg.get("texel", 8))
    charts, front = lmbake.build_charts(w, texel)
    print(f"{len(front):,} chart triangles, {len(charts):,} charts", flush=True)
    v = w["verts"]["pos"].astype(np.float64)
    faces = np.array(front)
    m = w["surfaces"]["mat"][faces[:, 3]]
    non_occluding = set(cfg.get("non_occluding") or [])
    mask = ~np.isin(m, [i for i, name in enumerate(w["materials"]) if name in non_occluding])
    m = m[mask]
    geometry = [v[faces[mask, k]] for k in range(3)]
    del front, faces
    # Select spatially coherent runs of charts throughout the map.
    groups = np.array_split(np.arange(len(charts)), min(8, len(charts)))
    samples = []
    remaining = rows
    for index, group in enumerate(groups):
        target = math.ceil(remaining / (len(groups) - index))
        selected = []
        area = 0
        for k in group:
            chart = charts[k]
            selected.append(dict(chart, x=0, y=0, px=0, py=0))
            area += chart["ns"] * chart["nr"]
            if area >= 2 * target:
                break
        tx = lmbake.chart_texels(selected, w, 1, 1)
        samples.append(tuple(tx[key][:target] for key in ("pos", "n", "tu", "tv")))
        remaining -= min(target, len(tx["pos"]))
    texels = tuple(np.concatenate(axes) for axes in zip(*samples))

    lights = []
    for l in cfg.get("lights", []):
        d = lmbake.norm(np.array(l.get("dir", [0, 0, -1]), float))
        ci = math.cos(math.radians(l.get("inner", 30)))
        co = math.cos(math.radians(l.get("outer", 45)))
        lights.append([*l["origin"], *l["color"], l["intensity"], l["radius"], l.get("size", 4.0),
                       *d, ci, co, l.get("type") == "spot", 0])
    radiance = np.array([np.array(cfg.get("albedo", {}).get(mat, cfg.get("default_albedo", [.5] * 3))) +
                         cfg.get("emissive", {}).get(mat, [0.] * 3) for mat in w["materials"]]) @ LUMA
    room = lmbake.room_bounds(w)
    return geometry, texels, np.array(lights, float).reshape(-1, 16), radiance[m], room


def trace_geometry(world, luminance, cfg):
    # The gather and shadow scene also sees the same optional prop AABBs,
    # oriented boxes and nonrendered shadow triangles as lmbake.
    corners = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                        [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    faces = [(a, b, c) for quad in quads for a, b, c in (quad[:3], (quad[0], quad[2], quad[3]))]
    boxes = []
    emission = []
    for box in cfg.get("occluders", ()):
        if "corners" in box:
            c = np.array(box["corners"], float)
        else:
            lo, hi = np.array([box["min"], box["max"]], float)
            c = lo + corners * (hi - lo)
        boxes.append(c[faces, :])
        emission.append(np.array(box.get("emissive") or [0.] * 3) @ LUMA)
    geometry = [[a] for a in world]
    if boxes:
        tri = np.concatenate(boxes)
        for k in range(3):
            geometry[k].append(tri[:, k])
        luminance = np.append(luminance, np.repeat(emission, len(faces)))
    occ = lmbake.occluder_triangles(cfg)
    if occ is not None:
        for k in range(3):
            geometry[k].append(occ[k])
        luminance = np.append(luminance, np.zeros(len(occ[0])))
    return [np.concatenate(parts) for parts in geometry], luminance


def timed(backend, fn, args, trials):
    os.environ["IWZ_RT_BACKEND"] = backend
    # Compile/JIT and upload on a small sample before wall-clock timing.
    n_arrays = {"gather_rays": 4, "sphere_rays": 1, "direct_light": 4, "visible": 2}[fn.__name__]
    fn(*(a[:16] for a in args[:n_arrays]), *args[n_arrays:])
    times = []
    out = None
    for _ in range(trials):
        del out
        start = time.perf_counter()
        out = fn(*args)
        times.append(time.perf_counter() - start)
    return times, out


def error(cpu, gpu):
    delta = np.abs(cpu - gpu)
    return dict(mae=float(delta.mean()), p99=float(np.quantile(delta, .99)), max=float(delta.max()),
                relative_mae=float(delta.mean() / max(np.abs(cpu).mean(), 1e-12)))


def hit_report(cpu, gpu, luminance):
    ct, cu, cv, cs = cpu
    gt, gu, gv, gs = gpu
    matched = (ct == gt) & (ct >= 0)
    # A controlled one-bounce input with material albedo + emission, a fixed sky
    # radiance, and black back faces. This isolates differences in ray outputs.
    def shade(t, s):
        return np.where(t < 0, .25, np.where(s > 0, luminance[np.maximum(t, 0)], 0)).mean(1)
    return dict(hit_id_agreement=float((ct == gt).mean()), hit_id_mismatch=int((ct != gt).sum()),
                hit_miss_agreement=float(((ct < 0) == (gt < 0)).mean()),
                side_agreement_on_matched_hits=float((cs[matched] == gs[matched]).mean()),
                bary_u=error(cu[matched], gu[matched]), bary_v=error(cv[matched], gv[matched]),
                luminance=error(shade(ct, cs), shade(gt, gs)))


def sample_vram(stop, samples):
    # CUDA free memory measures device-wide use (including driver/context and
    # unrelated allocations); CuPy's pool gives this process's reservation.
    while not stop.is_set():
        free, _ = cp.cuda.runtime.memGetInfo()
        samples.append((free, cp.get_default_memory_pool().total_bytes()))
        stop.wait(.02)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("emit", type=Path)
    parser.add_argument("lights", type=Path)
    parser.add_argument("--rows", type=int, default=65536)
    parser.add_argument("--rays", type=int, default=256)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--full-texels", type=int, default=5618319)
    args = parser.parse_args()
    set_num_threads(16)
    cfg = json.loads(args.lights.read_text(encoding="utf-8"))
    grid_geometry, texels, lights, luminance, room = read_sample(args.emit, cfg, args.rows)
    geometry, luminance = trace_geometry(grid_geometry, luminance, cfg)
    print(f"{len(texels[0]):,} sampled texels, {len(geometry[0]):,} triangles, {len(lights)} lights", flush=True)
    scene = rt.Scene(*geometry)
    free, _ = cp.cuda.runtime.memGetInfo()
    stop, memory = threading.Event(), []
    sampler = threading.Thread(target=sample_vram, args=(stop, memory), daemon=True)
    sampler.start()
    try:
        ray_count = len(texels[0]) * args.rays
        gather_args = (*texels, args.rays, 7, *scene.args())
        cpu_t, cpu = timed("cpu", rt.gather_rays, gather_args, args.trials)
        print(f"CPU gather {cpu_t}", flush=True)
        gpu_t, gpu = timed("gpu", rt.gather_rays, gather_args, args.trials)
        def gather_summary(ts):
            rate = ray_count / np.median(ts)
            return dict(seconds=ts, Mray_s=rate / 1e6, full_seconds=args.full_texels * args.rays / rate)
        report = {"gather": {"cpu": gather_summary(cpu_t), "gpu": gather_summary(gpu_t),
                             "speedup": float(np.median(cpu_t) / np.median(gpu_t))}}
        report["gather"].update(hit_report((*cpu[:3], cpu[4]), (*gpu[:3], gpu[4]), luminance))
        matched = (cpu[0] == gpu[0]) & (cpu[0] >= 0)
        report["gather"]["distance"] = error(cpu[3][matched], gpu[3][matched])
        id_changed = (cpu[0] != gpu[0]) & (cpu[0] >= 0) & (gpu[0] >= 0)
        if id_changed.any():
            close = np.abs(cpu[3][id_changed] - gpu[3][id_changed]) <= .001
            report["gather"]["changed_ids_within_0.001_world_units"] = float(close.mean())
        del cpu, gpu, matched, id_changed
        direct_args = (*texels, 3, lights, 1, *scene.args())
        cpu_t, cpu = timed("cpu", rt.direct_light, direct_args, args.trials)
        gpu_t, gpu = timed("gpu", rt.direct_light, direct_args, args.trials)
        report["direct"] = dict(cpu_s=cpu_t, gpu_s=gpu_t, speedup=float(np.median(cpu_t) / np.median(gpu_t)),
                                luminance=error(cpu[0] @ LUMA, gpu[0] @ LUMA), direction=error(cpu[1], gpu[1]))

        cell = int(cfg.get("probe_cell", 128))
        axes = [np.arange(room[k] + min(cell / 2, 48) if k == 2 else room[k] + cell / 2,
                          room[k + 3], cell) for k in range(3)]
        probes = np.array(np.meshgrid(*axes, indexing="ij")).reshape(3, -1).T
        probes = np.ascontiguousarray(probes[::max(1, len(probes) // 4096)][:4096])
        grid_scene = rt.Scene(*grid_geometry) if len(grid_geometry[0]) != len(geometry[0]) else scene
        sphere_args = (probes, args.rays, 3, *grid_scene.args())
        cpu_t, cpu = timed("cpu", rt.sphere_rays, sphere_args, args.trials)
        gpu_t, gpu = timed("gpu", rt.sphere_rays, sphere_args, args.trials)
        report["sphere"] = dict(cpu_s=cpu_t, gpu_s=gpu_t, rays=len(probes) * args.rays,
                                directions_equal=bool(np.array_equal(cpu[0], gpu[0])),
                                **hit_report(cpu[1:], gpu[1:], luminance))
        p, n, _, _ = texels
        vis_args = (p + n * .5, np.roll(p, 1, axis=0), *scene.args())
        cpu_t, cpu = timed("cpu", rt.visible, vis_args, args.trials)
        gpu_t, gpu = timed("gpu", rt.visible, vis_args, args.trials)
        report["visible"] = dict(cpu_s=cpu_t, gpu_s=gpu_t, rays=len(p), agreement=float((cpu == gpu).mean()))
    finally:
        stop.set()
        sampler.join()
    report.update(texels=len(texels[0]), triangles=len(geometry[0]), grid_triangles=len(grid_geometry[0]),
                  cpu_threads=get_num_threads(), cupy=cp.__version__, gpu=cp.cuda.runtime.getDeviceProperties(0)["name"].decode(),
                  device_delta_peak_mib=(free - min(f for f, _ in memory)) / 2**20,
                  cupy_pool_peak_mib=max(p for _, p in memory) / 2**20)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
