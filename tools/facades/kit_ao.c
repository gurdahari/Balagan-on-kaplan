/* Ambient occlusion and visibility for the facade kit. Built on the fly by kit.py (gcc -O3 -shared). */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float lo[3], hi[3]; int a, n; } Node;            /* n > 0: leaf with n triangles from a; else children a, a+1 */
typedef struct { const float *t; int *ix; float *cen; Node *nd; int nn; } Bvh;
static void bounds(Bvh *b, int s, int e, Node *n) {
  for (int k = 0; k < 3; k++) { n->lo[k] = 1e30f; n->hi[k] = -1e30f; }
  for (int i = s; i < e; i++) { const float *t = b->t + b->ix[i]*9; for (int v = 0; v < 3; v++) for (int k = 0; k < 3; k++) { float q = t[v*3+k]; if (q < n->lo[k]) n->lo[k] = q; if (q > n->hi[k]) n->hi[k] = q; } }
}
static void split(Bvh *b, int me, int s, int e) {
  Node *n = b->nd + me; bounds(b, s, e, n);
  if (e - s <= 4) { n->a = s; n->n = e - s; return; }
  float lo[3] = {1e30f,1e30f,1e30f}, hi[3] = {-1e30f,-1e30f,-1e30f}; for (int i = s; i < e; i++) for (int k = 0; k < 3; k++) { float q = b->cen[b->ix[i]*3+k]; if (q < lo[k]) lo[k] = q; if (q > hi[k]) hi[k] = q; }
  int ax = 0; if (hi[1]-lo[1] > hi[ax]-lo[ax]) ax = 1; if (hi[2]-lo[2] > hi[ax]-lo[ax]) ax = 2; float m = (lo[ax]+hi[ax])*.5f; int i = s, j = e - 1;
  while (i <= j) { if (b->cen[b->ix[i]*3+ax] < m) i++; else { int q = b->ix[i]; b->ix[i] = b->ix[j]; b->ix[j] = q; j--; } }
  if (i == s || i == e) i = (s + e) / 2;
  int c = b->nn; b->nn += 2; b->nd[me].a = c; b->nd[me].n = 0; split(b, c, s, i); split(b, c + 1, i, e);
}
static float hit(const float *t, const float *o, const float *d) {
  float e1[3], e2[3], p[3], q[3], s[3]; for (int k = 0; k < 3; k++) { e1[k] = t[3+k]-t[k]; e2[k] = t[6+k]-t[k]; s[k] = o[k]-t[k]; }
  p[0] = d[1]*e2[2]-d[2]*e2[1]; p[1] = d[2]*e2[0]-d[0]*e2[2]; p[2] = d[0]*e2[1]-d[1]*e2[0]; float a = e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2]; if (fabsf(a) < 1e-12f) return -1;
  float f = 1/a, u = f*(s[0]*p[0]+s[1]*p[1]+s[2]*p[2]); if (u < -1e-5f || u > 1.00001f) return -1;
  q[0] = s[1]*e1[2]-s[2]*e1[1]; q[1] = s[2]*e1[0]-s[0]*e1[2]; q[2] = s[0]*e1[1]-s[1]*e1[0]; float v = f*(d[0]*q[0]+d[1]*q[1]+d[2]*q[2]); if (v < -1e-5f || u+v > 1.00001f) return -1;
  return f*(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2]);
}
static float trace(const Bvh *b, const float *o, const float *d, float best, int *who) {
  int st[64], sp = 0; st[sp++] = 0; float iv[3]; for (int k = 0; k < 3; k++) iv[k] = 1.f / (fabsf(d[k]) < 1e-9f ? (d[k] < 0 ? -1e-9f : 1e-9f) : d[k]); *who = -1;
  while (sp) { const Node *n = b->nd + st[--sp]; float a = 0, z = best; for (int k = 0; k < 3; k++) { float p = (n->lo[k]-o[k])*iv[k], q = (n->hi[k]-o[k])*iv[k]; if (p > q) { float w = p; p = q; q = w; } if (p > a) a = p; if (q < z) z = q; } if (a > z + 1e-6f) continue;
    if (n->n > 0) { for (int i = n->a; i < n->a + n->n; i++) { float t = hit(b->t + b->ix[i]*9, o, d); if (t > 1e-4f && t < best) { best = t; *who = b->ix[i]; } } } else { st[sp++] = n->a; st[sp++] = n->a + 1; } }
  return best;
}
/* tri [nt][9], w [nt] weight of each triangle as an occluder, pts [np][6] position + normal; planes [npl][9]: axis, position, weight, sign, opening yes/no, its x0 y0 x1 y1 ; out ambient occlusion 0..1, open = share of rays that leave or fly at least 0.4 m before they meet the wall or the ground (a place to look from) */
void ao(const float *tri, int nt, const float *w, const float *pts, int np, int nr, float dist, const float *pl, int npl, float *out, float *open) {
  Bvh b = { tri, malloc(sizeof(int)*(nt+1)), malloc(sizeof(float)*3*(nt+1)), malloc(sizeof(Node)*(2*nt+4)), 1 };
  for (int i = 0; i < nt; i++) { b.ix[i] = i; for (int k = 0; k < 3; k++) b.cen[i*3+k] = (tri[i*9+k]+tri[i*9+3+k]+tri[i*9+6+k])/3; } if (nt) split(&b, 0, 0, nt);
  for (int i = 0; i < np; i++) { const float *p = pts + i*6, *n = p + 3; float u[3], v[3]; if (fabsf(n[1]) < .9f) { u[0] = n[2]; u[1] = 0; u[2] = -n[0]; } else { u[0] = 0; u[1] = -n[2]; u[2] = n[1]; } float m = sqrtf(u[0]*u[0]+u[1]*u[1]+u[2]*u[2])+1e-9f; for (int k = 0; k < 3; k++) u[k] /= m; v[0] = n[1]*u[2]-n[2]*u[1]; v[1] = n[2]*u[0]-n[0]*u[2]; v[2] = n[0]*u[1]-n[1]*u[0];
    unsigned h = 2166136261u; for (int k = 0; k < 6; k++) { int q = (int)lrintf(p[k]*2000); h = (h ^ (unsigned)q) * 16777619u; } float rot = (h & 0xffff) / 65536.f, occ = 0, esc = 0;
    for (int r = 0; r < nr; r++) { unsigned x = r; x = (x << 16) | (x >> 16); x = ((x & 0x55555555u) << 1) | ((x & 0xAAAAAAAAu) >> 1); x = ((x & 0x33333333u) << 2) | ((x & 0xCCCCCCCCu) >> 2); x = ((x & 0x0F0F0F0Fu) << 4) | ((x & 0xF0F0F0F0u) >> 4); x = ((x & 0x00FF00FFu) << 8) | ((x & 0xFF00FF00u) >> 8);
      float e1 = (r + .5f)/nr, e2 = x*2.3283064365386963e-10f + rot; e2 -= floorf(e2); float s = sqrtf(e1), c = sqrtf(1-e1), f = 6.2831853f*e2, cu = s*cosf(f), cv = s*sinf(f), d[3]; for (int k = 0; k < 3; k++) d[k] = n[k]*c + u[k]*cu + v[k]*cv;
      int who, pla = 0; float t = nt ? trace(&b, p, d, 1e9f, &who) : 1e9f, wt = 0; if (t < 1e8f) wt = w[who];
      for (int k = 0; k < npl; k++) { const float *q = pl + k*9; int ax = (int)q[0]; if (d[ax]*q[3] < -1e-6f) { float tt = (q[1]-p[ax])/d[ax]; if (tt > -1e-3f && tt < t) {
        if (q[4] > 0) { float hx = p[0]+d[0]*tt, hy = p[1]+d[1]*tt; if (hx > q[5] && hx < q[7] && hy > q[6] && hy < q[8]) continue; } t = tt < 0 ? 0 : tt; wt = q[2]; pla = 1; } } }
      if (t >= 1e8f || (pla && t > .4f)) esc += 1; float D = pla && dist > 1.3f ? 1.3f : dist; if (t < D) { float g = 1 - t/D; occ += wt * g; } }
    out[i] = 1 - occ/nr; open[i] = esc/nr; }
  free(b.ix); free(b.cen); free(b.nd);
}
