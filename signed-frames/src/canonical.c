#include <stdint.h>
#include <string.h>

/* Exact canonical edge-bitmask for an n-vertex graph (n <= 8).
   Uses 3-round degree + neighbor-degree color refinement, then exact
   backtracking over permutations respecting color classes to minimize the
   n*(n-1)/2-bit upper-triangular adjacency bitmask. */
static inline int popc(int x) { return __builtin_popcount((unsigned)x); }

static void perm_dfs(
    int n, const int *adj, const int *cls_start, const int *cls_len, int n_cls,
    int cur_cls, int pos_in_cls, int *cls_verts, int *perm, int *used,
    uint32_t *best_mask
) {
    if (cur_cls == n_cls) {
        uint32_t m = 0;
        int bit = 0;
        for (int i = 0; i < n; i++) {
            int ai = adj[perm[i]];
            for (int j = i + 1; j < n; j++) {
                if ((ai >> perm[j]) & 1) m |= (1U << bit);
                bit++;
            }
        }
        if (m < *best_mask) *best_mask = m;
        return;
    }
    int base = cls_start[cur_cls];
    int len = cls_len[cur_cls];
    int out_idx = base + pos_in_cls;
    for (int k = 0; k < len; k++) {
        int v = cls_verts[base + k];
        if (used[v]) continue;
        used[v] = 1;
        perm[out_idx] = v;
        if (pos_in_cls + 1 == len) {
            perm_dfs(n, adj, cls_start, cls_len, n_cls, cur_cls + 1, 0, cls_verts, perm, used, best_mask);
        } else {
            perm_dfs(n, adj, cls_start, cls_len, n_cls, cur_cls, pos_in_cls + 1, cls_verts, perm, used, best_mask);
        }
        used[v] = 0;
    }
}

uint32_t canonical_mask_n8(int n, uint32_t edge_mask) {
    int adj[8] = {0};
    int bit = 0;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if ((edge_mask >> bit) & 1U) {
                adj[i] |= (1 << j);
                adj[j] |= (1 << i);
            }
            bit++;
        }
    }
    /* Compute 3-round WL-like integer signatures */
    uint64_t sig[8];
    int col[8];
    for (int i = 0; i < n; i++) col[i] = popc(adj[i]);
    for (int rnd = 0; rnd < 3; rnd++) {
        for (int i = 0; i < n; i++) {
            int nb_cols[8];
            int cnt = 0;
            for (int j = 0; j < n; j++) {
                if ((adj[i] >> j) & 1) nb_cols[cnt++] = col[j];
            }
            /* Insertion sort nb_cols */
            for (int a = 1; a < cnt; a++) {
                int key = nb_cols[a], b = a - 1;
                while (b >= 0 && nb_cols[b] > key) { nb_cols[b + 1] = nb_cols[b]; b--; }
                nb_cols[b + 1] = key;
            }
            uint64_t h = (uint64_t)col[i];
            for (int a = 0; a < cnt; a++) h = (h << 4) | (uint64_t)(nb_cols[a] & 15);
            sig[i] = h;
        }
        /* Compress sigs to sorted ranks */
        uint64_t uniq[8];
        int nu = 0;
        for (int i = 0; i < n; i++) {
            int found = 0;
            for (int j = 0; j < nu; j++) if (uniq[j] == sig[i]) { found = 1; break; }
            if (!found) uniq[nu++] = sig[i];
        }
        for (int a = 1; a < nu; a++) {
            uint64_t key = uniq[a]; int b = a - 1;
            while (b >= 0 && uniq[b] > key) { uniq[b + 1] = uniq[b]; b--; }
            uniq[b + 1] = key;
        }
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < nu; j++) if (uniq[j] == sig[i]) { col[i] = j; break; }
        }
    }
    int cls_verts[8], cls_start[8], cls_len[8];
    int n_cls = 0, ptr = 0;
    for (int c = 0; c < n; c++) {
        int start = ptr;
        for (int i = 0; i < n; i++) if (col[i] == c) cls_verts[ptr++] = i;
        if (ptr > start) {
            cls_start[n_cls] = start;
            cls_len[n_cls] = ptr - start;
            n_cls++;
        }
    }
    int perm[8], used[8] = {0};
    uint32_t best = 0xFFFFFFFFU;
    perm_dfs(n, adj, cls_start, cls_len, n_cls, 0, 0, cls_verts, perm, used, &best);
    return best;
}

void batch_canonical_n8(int n, int count, const uint32_t *in_masks, uint32_t *out_masks) {
    for (int i = 0; i < count; i++) {
        out_masks[i] = canonical_mask_n8(n, in_masks[i]);
    }
}
