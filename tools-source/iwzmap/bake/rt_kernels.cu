// Float32 traversal of the CPU BVH in its original right-first order.
struct Node {
    float3 lo;
    int link;  // right child, or ~(4 * first_triangle + triangle_count - 1)
    float3 hi;
    int escape;
};
struct Triangle { float3 a, e1, e2; };
static_assert(sizeof(Node) == 32 && sizeof(Triangle) == 36, "unexpected scene layout");

struct Hit { float t, u, v; int index; signed char side; };

__device__ float3 add(float3 a, float3 b) {
    return make_float3(a.x + b.x, a.y + b.y, a.z + b.z);
}

__device__ float3 sub(float3 a, float3 b) {
    return make_float3(a.x - b.x, a.y - b.y, a.z - b.z);
}

__device__ float3 scale(float3 a, float s) {
    return make_float3(a.x * s, a.y * s, a.z * s);
}

__device__ float dot(float3 a, float3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

__device__ float3 cross(float3 a, float3 b) {
    return make_float3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z,
                       a.x * b.y - a.y * b.x);
}

__device__ float inv_dir(float d) {
    return fabsf(d) > 1e-12f ? 1.f / d : 1e12f;
}

__device__ bool intersects_box(float3 o, float3 inv, const Node &node, float best) {
    const float3 a = sub(node.lo, o);
    const float3 b = sub(node.hi, o);
    const float ax = a.x * inv.x, bx = b.x * inv.x;
    const float ay = a.y * inv.y, by = b.y * inv.y;
    const float az = a.z * inv.z, bz = b.z * inv.z;
    const float lo = fmaxf(0.f, fmaxf(fminf(ax, bx), fmaxf(fminf(ay, by), fminf(az, bz))));
    const float hi = fminf(best, fminf(fmaxf(ax, bx), fminf(fmaxf(ay, by), fmaxf(az, bz))));
    return lo <= hi;
}

template <bool any_hit>
__device__ Hit trace(float3 o, float3 d, float limit, const Node *nodes, const Triangle *triangles) {
    const float3 inv = make_float3(inv_dir(d.x), inv_dir(d.y), inv_dir(d.z));
    Hit hit = {limit, 0.f, 0.f, -1, 0};
    for (int nd = 0; nd >= 0;) {
        const Node node = nodes[nd];
        nd = node.escape;
        if (!intersects_box(o, inv, node, hit.t)) continue;
        if (node.link >= 0) {
            nd = node.link;
            continue;
        }
        const int leaf = ~node.link;
        const int first = leaf / 4;
        const int end = first + (leaf % 4) + 1;
        for (int i = first; i < end; ++i) {
            const Triangle tri = triangles[i];
            const float3 p = cross(d, tri.e2);
            const float det = dot(tri.e1, p);
            if (fabsf(det) < 1e-12f) continue;
            const float inv_det = 1.f / det;
            const float3 delta = sub(o, tri.a);
            const float u = dot(delta, p) * inv_det;
            if (u < 0.f || u > 1.f) continue;
            const float3 q = cross(delta, tri.e1);
            const float v = dot(d, q) * inv_det;
            if (v < 0.f || u + v > 1.f) continue;
            const float t = dot(tri.e2, q) * inv_det;
            if (t <= 1e-4f || t >= hit.t) continue;
            hit = {t, u, v, i, static_cast<signed char>(det > 0.f ? 1 : -1)};
            if (any_hit) return hit;
        }
    }
    return hit;
}

__device__ float sample(unsigned i, unsigned j) {
    unsigned x = i * 0x9E3779B1u + j * 0x85EBCA77u + 0x165667B1u;
    x = (x ^ (x >> 15)) * 0x2C1B3C6Du;
    x = (x ^ (x >> 12)) * 0x297A2D39u;
    x ^= x >> 15;
    return (x & 0xFFFFFFu) * (1.f / 16777216.f);
}

extern "C" __global__ void gather_rays(
    const float3 *pos, const float3 *nrm, const float3 *tu, const float3 *tv,
    int n, int nrays, int sq, unsigned seed, unsigned offset,
    const Node *nodes, const Triangle *triangles, const int *order,
    int *tri, float *u, float *v, float *dist, signed char *side
) {
    const int ray = blockIdx.x * blockDim.x + threadIdx.x;
    const int row = ray / nrays, k = ray % nrays;
    if (row >= n) return;
    const unsigned i = offset + row;
    const unsigned j = k + seed;
    float r1 = sample(i, j), r2 = sample(i + 7, j);
    if (k < sq * sq) {
        r1 = (k % sq + r1) / sq;
        r2 = (k / sq + r2) / sq;
    }
    float sin_phi, cos_phi;
    sincosf(6.2831853f * r1, &sin_phi, &cos_phi);
    const float sr = sqrtf(r2);
    const float3 normal = nrm[row];
    float3 tangent = fabsf(normal.z) < 0.999f ? make_float3(-normal.y, normal.x, 0.f)
                                               : make_float3(0.f, -normal.z, normal.y);
    tangent = scale(tangent, rsqrtf(dot(tangent, tangent)));
    const float3 bitangent = cross(normal, tangent);
    const float3 d = add(add(scale(tangent, sr * cos_phi), scale(bitangent, sr * sin_phi)),
                         scale(normal, sqrtf(fmaxf(0.f, 1.f - r2))));
    const float fu = sample(i * 3, j) * 2.f - 1.f;
    const float fv = sample(i * 5, j) * 2.f - 1.f;
    const float3 o = add(add(add(pos[row], scale(tu[row], fu)), scale(tv[row], fv)),
                         scale(normal, 0.5f));
    const Hit hit = trace<false>(o, d, 1e9f, nodes, triangles);
    tri[ray] = hit.index < 0 ? -1 : order[hit.index];
    u[ray] = hit.u;
    v[ray] = hit.v;
    dist[ray] = hit.t;
    side[ray] = hit.side;
}

extern "C" __global__ void sphere_rays(
    const float3 *pos, const float3 *dirs, int n, int nrays,
    const Node *nodes, const Triangle *triangles, const int *order,
    int *tri, float *u, float *v, signed char *side
) {
    const int ray = blockIdx.x * blockDim.x + threadIdx.x;
    const int row = ray / nrays;
    if (row >= n) return;
    const Hit hit = trace<false>(pos[row], dirs[ray % nrays], 1e9f, nodes, triangles);
    tri[ray] = hit.index < 0 ? -1 : order[hit.index];
    u[ray] = hit.u;
    v[ray] = hit.v;
    side[ray] = hit.side;
}

extern "C" __global__ void gather_radiance_mean(
    const float3 *radiance, const int *indices, int rows, int rays, float3 *out
) {
    // One warp per texel. Adjacent lanes read adjacent hit IDs and reduce
    // RGB in registers without materializing the gathered rays in memory.
    const int row = (blockIdx.x * blockDim.x + threadIdx.x) / warpSize;
    const int lane = threadIdx.x % warpSize;
    if (row >= rows) return;
    const int *hits = indices + row * rays;
    float3 sum = make_float3(0.f, 0.f, 0.f);
    for (int ray = lane; ray < rays; ray += warpSize) {
        sum = add(sum, radiance[hits[ray]]);
    }
    for (int offset = warpSize / 2; offset > 0; offset /= 2) {
        sum.x += __shfl_down_sync(0xffffffff, sum.x, offset);
        sum.y += __shfl_down_sync(0xffffffff, sum.y, offset);
        sum.z += __shfl_down_sync(0xffffffff, sum.z, offset);
    }
    if (lane == 0) out[row] = scale(sum, 1.f / rays);
}

extern "C" __global__ void visible(
    const float3 *p, const float3 *q, int n,
    const Node *nodes, const Triangle *triangles, bool *out
) {
    const int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    const float3 delta = sub(q[i], p[i]);
    const float length = sqrtf(dot(delta, delta));
    out[i] = length < 1e-6f || trace<true>(p[i], scale(delta, 1.f / length),
                                         length - 0.5f, nodes, triangles).index < 0;
}

extern "C" __global__ void direct_light(
    const float3 *pos, const float3 *nrm, const float3 *tu, const float3 *tv,
    int n, int subsamples, const float *lights, int nlights, unsigned seed, unsigned offset,
    const Node *nodes, const Triangle *triangles, float3 *E, float3 *W
) {
    const int row = blockIdx.x * blockDim.x + threadIdx.x;
    if (row >= n) return;
    const unsigned i = offset + row;
    const float3 normal = nrm[row];
    float3 energy = make_float3(0.f, 0.f, 0.f);
    float3 weighted = energy;
    const int ns = subsamples * subsamples;
    for (int s = 0; s < ns; ++s) {
        const float fu = (s % subsamples + sample(i, s * 7 + seed)) / subsamples * 2.f - 1.f;
        const float fv = (s / subsamples + sample(i, s * 7 + 3 + seed)) / subsamples * 2.f - 1.f;
        const float3 o = add(add(add(pos[row], scale(tu[row], fu)), scale(tv[row], fv)),
                             scale(normal, 0.5f));
        for (int k = 0; k < nlights; ++k) {
            const float *L = lights + 16 * k;
            const float3 center = sub(make_float3(L[0], L[1], L[2]), o);
            // The light jitter has length at most abs(size). Cull distant/back-facing lights before the hash and trig.
            const float radius = L[7] + fabsf(L[8]) + 0.01f;
            if (dot(center, center) > radius * radius ||
                dot(normal, center) < -fabsf(L[8]) * sqrtf(dot(normal, normal)) - 0.01f) continue;
            const float r1 = sample(i * 31 + k, s + seed * 13);
            const float r2 = sample(i * 17 + k, s + 5 + seed * 13);
            const float r3 = sample(i * 13 + k, s + 9 + seed);
            const float jz = 2.f * r1 - 1.f;
            const float jr = sqrtf(fmaxf(0.f, 1.f - jz * jz)) * L[8] * r3;
            float sin_ja, cos_ja;
            sincosf(6.2831853f * r2, &sin_ja, &cos_ja);
            const float3 delta = add(center, make_float3(jr * cos_ja, jr * sin_ja, jz * L[8] * r3));
            const float dist2 = dot(delta, delta);
            const float dist = sqrtf(dist2);
            if (dist < 1e-3f || dist > L[7]) continue;
            const float3 d = scale(delta, 1.f / dist);
            const float cosine = dot(normal, d);
            if (cosine <= 0.f) continue;
            const float q = dist / L[7];
            const float q2 = q * q;
            const float window = fmaxf(0.f, 1.f - q2 * q2);
            float att = (10000.f / fmaxf(dist2, 256.f)) * window * window;
            if (L[14] > 0.5f) {
                const float cd = -dot(d, make_float3(L[9], L[10], L[11]));
                if (cd <= L[13]) continue;
                const float t = fminf(1.f, (cd - L[13]) / fmaxf(L[12] - L[13], 1e-4f));
                att *= t * t * (3.f - 2.f * t);
            }
            if (trace<true>(o, d, dist - 1.f, nodes, triangles).index >= 0) continue;
            const float3 rgb = scale(make_float3(L[3], L[4], L[5]), L[6] * att * cosine);
            energy = add(energy, rgb);
            weighted = add(weighted, scale(d, dot(rgb, make_float3(0.2126f, 0.7152f, 0.0722f))));
        }
    }
    E[row] = scale(energy, 1.f / ns);
    W[row] = scale(weighted, 1.f / ns);
}
