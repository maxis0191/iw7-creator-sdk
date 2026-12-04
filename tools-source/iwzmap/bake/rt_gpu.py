"""CuPy/NVRTC backend for rt. The baker still owns the inputs and results as NumPy arrays."""
from functools import lru_cache
from pathlib import Path
import weakref

import cupy as cp
from cupy_backends.cuda.libs import nvrtc
import numpy as np

BLOCK = 128
MAX_ROWS = 65536
MAX_RAYS = 4 * 1024 * 1024


def check_available():
    if not cp.cuda.runtime.getDeviceCount():
        raise RuntimeError("no CUDA device")
    nvrtc.getVersion()


@lru_cache(maxsize=1)
def _source():
    return Path(__file__).with_name("rt_kernels.cu").read_text(encoding="ascii")


@lru_cache(maxsize=5)
def _kernel(name):
    return cp.RawKernel(_source(), name, backend="nvrtc", options=("--std=c++11",))


def _upload(scene):
    v0, v1, v2, bmin, bmax, left, right, start, count, order = scene
    order = np.ascontiguousarray(order, dtype=np.int32)
    a = v0[order]
    triangles = np.empty((len(order), 9), dtype=np.float32)
    triangles[:, :3] = a
    triangles[:, 3:6] = v1[order] - a
    triangles[:, 6:] = v2[order] - a

    # These are the same nodes as the CPU uses, with links threaded in the
    # CPU's right-first visit order. Escape links replace a stack per ray.
    nodes = np.empty((len(count), 8), dtype=np.float32)
    nodes[:, :3] = np.nextafter(bmin.astype(np.float32), np.float32(-np.inf))
    nodes[:, 4:7] = np.nextafter(bmax.astype(np.float32), np.float32(np.inf))
    links = nodes.view(np.int32)
    links[:, 3] = np.where(count > 0, ~(4 * start + count - 1), right)
    escape = links[:, 7]
    escape[0] = -1
    for parent in np.flatnonzero(count == 0):
        escape[right[parent]] = left[parent]
        escape[left[parent]] = escape[parent]
    return cp.asarray(nodes), cp.asarray(triangles), cp.asarray(order)


# The baker traces many chunks against the same immutable BVH. Hold one
# upload per active scene, without retaining its host arrays or pinning VRAM
# after the scene has gone away.
_scenes = {}


def _scene(*arrays):
    key = (cp.cuda.Device().id, id(arrays[0]))
    entry = _scenes.get(key)
    if entry is not None and all(ref() is arg for ref, arg in zip(entry[0], arrays)):
        return entry[1]
    uploaded = _upload(arrays)

    def forget(ref):
        entry = _scenes.get(key)
        if entry is not None and any(ref is item for item in entry[0]):
            _scenes.pop(key, None)

    _scenes[key] = (tuple(weakref.ref(arg, forget) for arg in arrays), uploaded)
    return uploaded


def _launch(name, size, args):
    _kernel(name)(((size + BLOCK - 1) // BLOCK,), (BLOCK,), args)


def _chunks(rows, rays=1):
    limit = min(MAX_ROWS, max(1, MAX_RAYS // max(1, rays)))
    for start in range(0, rows, limit):
        yield slice(start, min(start + limit, rows))


def _float(a):
    return cp.asarray(np.ascontiguousarray(a, dtype=np.float32))


def _seed(n):
    return np.uint32(int(n) & 0xFFFFFFFF)


def _ray_outputs(n, nrays, distance):
    dtypes = (np.int32, np.float32, np.float32)
    if distance:
        dtypes += (np.float32,)
    return tuple(np.empty((n, nrays), dtype=dtype) for dtype in (*dtypes, np.int8))


def _ray_chunks(name, pos, nrays, scene, outputs, inputs):
    if not len(pos) or not nrays:
        return outputs
    gpu_scene = _scene(*scene)
    for chunk in _chunks(len(pos), nrays):
        n = chunk.stop - chunk.start
        device_out = tuple(cp.empty((n, nrays), dtype=out.dtype) for out in outputs)
        _launch(name, n * nrays, (*inputs(chunk, n), *gpu_scene, *device_out))
        for dev, out in zip(device_out, outputs):
            dev.get(out=out[chunk])
    return outputs


def gather_rays(pos, nrm, tu, tv, nrays, seed, v0, v1, v2, bmin, bmax, left, right, start, count, order):
    sq = np.int32(int(nrays ** 0.5))

    def inputs(chunk, n):
        xyz = (_float(x[chunk]) for x in (pos, nrm, tu, tv))
        return (*xyz, np.int32(n), np.int32(nrays), sq, _seed(seed), _seed(chunk.start))

    return _ray_chunks("gather_rays", pos, nrays, (v0, v1, v2, bmin, bmax, left, right, start, count, order),
                       _ray_outputs(len(pos), nrays, distance=True), inputs)


def sphere_rays(pos, nrays, seed, v0, v1, v2, bmin, bmax, left, right, start, count, order):
    from rt import _sphere_directions

    dirs = _sphere_directions(nrays, seed)
    gpu_dirs = _float(dirs) if len(pos) and nrays else None

    def inputs(chunk, n):
        return _float(pos[chunk]), gpu_dirs, np.int32(n), np.int32(nrays)

    rays = _ray_chunks("sphere_rays", pos, nrays, (v0, v1, v2, bmin, bmax, left, right, start, count, order),
                       _ray_outputs(len(pos), nrays, distance=False), inputs)
    return dirs, *rays


def direct_light(pos, nrm, tu, tv, sub, lights, seed, v0, v1, v2, bmin, bmax, left, right, start, count, order):
    energy = np.zeros((len(pos), 3))
    weighted = np.zeros_like(energy)
    if not len(pos) or not len(lights):
        return energy, weighted
    gpu_lights = _float(lights)
    nodes, triangles, _ = _scene(v0, v1, v2, bmin, bmax, left, right, start, count, order)
    for chunk in _chunks(len(pos)):
        n = chunk.stop - chunk.start
        xyz = (_float(x[chunk]) for x in (pos, nrm, tu, tv))
        e = cp.empty((n, 3), dtype=np.float32)
        w = cp.empty_like(e)
        _launch("direct_light", n, (*xyz, np.int32(n), np.int32(sub), gpu_lights, np.int32(len(lights)),
                                   _seed(seed), _seed(chunk.start), nodes, triangles, e, w))
        energy[chunk], weighted[chunk] = e.get(), w.get()
    return energy, weighted


def visible(p, q, v0, v1, v2, bmin, bmax, left, right, start, count, order):
    out = np.empty(len(p), dtype=np.bool_)
    if not len(p):
        return out
    nodes, triangles, _ = _scene(v0, v1, v2, bmin, bmax, left, right, start, count, order)
    for chunk in _chunks(len(p)):
        n = chunk.stop - chunk.start
        result = cp.empty(n, dtype=out.dtype)
        _launch("visible", n, (_float(p[chunk]), _float(q[chunk]), np.int32(n), nodes, triangles, result))
        result.get(out=out[chunk])
    return out


def gather_radiance_mean(radiance, indices):
    rows, rays = indices.shape
    out = np.empty((rows, 3), dtype=np.float32)
    if not rows:
        return out
    if not rays:
        out.fill(np.nan)
        return out

    # One radiance upload and a reusable index buffer of at most 128 MiB at
    # 512 rays per texel. Copy directly from the baker's contiguous arrays.
    capacity = min(rows, MAX_ROWS, max(1, (32 * 1024 * 1024) // rays))
    device_rad = cp.empty(radiance.shape, dtype=np.float32)
    device_rad.set(radiance)
    device_indices = cp.empty((capacity, rays), dtype=np.int32)
    device_out = cp.empty((capacity, 3), dtype=np.float32)
    for start in range(0, rows, capacity):
        chunk = slice(start, min(start + capacity, rows))
        count = chunk.stop - chunk.start
        device_indices[:count].set(indices[chunk])
        _launch("gather_radiance_mean", count * 32,
                (device_rad, device_indices, np.int32(count), np.int32(rays), device_out))
        device_out[:count].get(out=out[chunk])
    return out


# These cover absent drivers/DLLs, compilation, allocation and device errors.
# Programming errors in host-side array handling still propagate.
CUDA_ERRORS = (OSError, RuntimeError, cp.cuda.runtime.CUDARuntimeError,
               cp.cuda.memory.OutOfMemoryError, cp.cuda.compiler.CompileException)
