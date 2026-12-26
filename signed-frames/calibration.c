#include <stdint.h>
#include <string.h>

static inline int popc32(uint32_t x) { return __builtin_popcount(x); }

/* SL(2,2) canonical lifts matching Python SL2_ELEMENTS order:
   0: I=(1,0,0,1)    Z->Z(+), X->X(+), Y->Y(+)
   1: S=(1,1,0,1)    Z->Z(+), X->Y(+), Y->X(-)
   2: Vx=(1,0,1,1)   Z->Y(+), X->X(+), Y->Z(-)
   3: H=(0,1,1,0)    Z->X(+), X->Z(+), Y->Y(-)
   4: C3=(0,1,1,1)   Z->X(+), X->Y(+), Y->Z(+)
   5: C32=(1,1,1,0)  Z->Y(+), X->Z(+), Y->X(+)
*/
static const uint8_t SL2_OUT_P[6][4] = {
    {0, 1, 2, 3},
    {0, 3, 2, 1},
    {0, 1, 3, 2},
    {0, 2, 1, 3},
    {0, 3, 1, 2},
    {0, 2, 3, 1},
};
static const uint8_t SL2_OUT_S[6][4] = {
    {0, 0, 0, 0},
    {0, 0, 0, 1},
    {0, 0, 0, 1},
    {0, 0, 0, 1},
    {0, 0, 0, 0},
    {0, 0, 0, 0},
};
/* For choice c in {0:(0,1), 1:(1,0), 2:(1,1)} and t in {0,1}: exact SL2 index */
static const uint8_t CD_T_TO_Q[3][2] = {
    {0, 1}, /* (0,1): I or S */
    {3, 5}, /* (1,0): H or C3^2 */
    {2, 4}, /* (1,1): Vx or C3 */
};
static const uint8_t CD_A0[3] = {1, 0, 1};
static const uint8_t CD_B0[3] = {0, 1, 0};
static const uint8_t CD_C[3]  = {0, 1, 1};
static const uint8_t CD_D[3]  = {1, 0, 1};

static inline int graph_gen_prod_sign(int n, const uint32_t *adj, uint32_t smask) {
    int edges_twice = 0, odd_cnt = 0;
    uint32_t m = smask;
    while (m) {
        int v = __builtin_ctz(m);
        int d = popc32(adj[v] & smask);
        edges_twice += d;
        odd_cnt += (d & 1);
        m &= m - 1;
    }
    return ((edges_twice >> 1) + (odd_cnt >> 1)) & 1;
}

static int f2_invert(int k, const uint32_t *rows, uint32_t *inv) {
    uint32_t aug[16];
    for (int i = 0; i < k; i++) aug[i] = rows[i] | (1U << (k + i));
    for (int col = 0; col < k; col++) {
        int piv = -1;
        for (int r = col; r < k; r++) {
            if ((aug[r] >> col) & 1U) { piv = r; break; }
        }
        if (piv == -1) return 0;
        if (piv != col) { uint32_t tmp = aug[col]; aug[col] = aug[piv]; aug[piv] = tmp; }
        uint32_t pv = aug[col];
        for (int r = 0; r < k; r++) {
            if (r != col && ((aug[r] >> col) & 1U)) aug[r] ^= pv;
        }
    }
    for (int i = 0; i < k; i++) inv[i] = aug[i] >> k;
    return 1;
}

static int f2_solvable(int m, int nvars, uint64_t *aug) {
    int row_idx = 0;
    for (int col = 0; col < nvars; col++) {
        int piv = -1;
        for (int r = row_idx; r < m; r++) {
            if ((aug[r] >> col) & 1ULL) { piv = r; break; }
        }
        if (piv == -1) continue;
        if (piv != row_idx) { uint64_t t = aug[row_idx]; aug[row_idx] = aug[piv]; aug[piv] = t; }
        uint64_t pv = aug[row_idx];
        for (int r = 0; r < m; r++) {
            if (r != row_idx && ((aug[r] >> col) & 1ULL)) aug[r] ^= pv;
        }
        row_idx++;
    }
    for (int r = row_idx; r < m; r++) {
        if ((aug[r] >> nvars) & 1ULL) return 0;
    }
    return 1;
}

static int check_signed_lift_c(
    int n, const uint32_t *adj_G, const uint32_t *adj_H,
    const uint8_t *q_idx, uint32_t cal_mask, int k, const int *uncal_pos
) {
    int nvars = 2 * k;
    uint64_t aug[16];
    for (int j = 0; j < n; j++) {
        int sig = 0;
        uint32_t x_sup = 0;
        uint64_t row_m = 0;
        uint32_t g_nb = adj_G[j];
        for (int i = 0; i < n; i++) {
            int p_in = 0;
            if (i == j) p_in = 1;
            else if ((g_nb >> i) & 1U) p_in = 2;
            else continue;
            uint8_t qi = q_idx[i];
            uint8_t po = SL2_OUT_P[qi][p_in];
            sig ^= SL2_OUT_S[qi][p_in];
            if (po & 1) x_sup |= (1U << i);
            if (!((cal_mask >> i) & 1U)) {
                int base = 2 * uncal_pos[i];
                if (po & 1) row_m |= (1ULL << base);
                if (po & 2) row_m |= (1ULL << (base + 1));
            }
        }
        int tau = graph_gen_prod_sign(n, adj_H, x_sup);
        aug[j] = row_m | ((uint64_t)(sig ^ tau) << nvars);
    }
    return f2_solvable(n, nvars, aug);
}

static int test_one_choice(
    int n, int nc, int k, const uint32_t *adj, uint32_t cal_mask,
    const int *cal, const int *uncal, const int *uncal_pos,
    const uint32_t *g_uu, const uint32_t *g_cu, const int *choice, int mode
) {
    uint32_t M_rows[16], M_inv[16];
    uint32_t c_bits = 0;
    int all_id = 1;
    for (int i = 0; i < k; i++) {
        int ch = choice[i];
        if (ch != 0) all_id = 0;
        uint32_t r = (CD_C[ch] ? g_uu[i] : 0U) ^ (CD_D[ch] ? (1U << i) : 0U);
        M_rows[i] = r;
        if (CD_C[ch]) c_bits |= (1U << i);
    }
    if (all_id || !f2_invert(k, M_rows, M_inv)) return 0;
    uint32_t gprime_cu[16];
    for (int ic = 0; ic < nc; ic++) {
        uint32_t vr = g_cu[ic], prod = 0, x = vr;
        while (x) {
            int r = __builtin_ctz(x);
            prod ^= M_inv[r];
            x &= x - 1;
        }
        gprime_cu[ic] = prod;
        if (popc32(prod & c_bits & vr) & 1) return 0;
    }
    uint32_t adj_H[16] = {0};
    uint8_t q_idx[16] = {0};
    for (int ic = 0; ic < nc; ic++) {
        int c = cal[ic];
        uint32_t pc = gprime_cu[ic] & c_bits;
        uint32_t rh = adj[c] & cal_mask;
        for (int jc = 0; jc < nc; jc++) {
            if (jc != ic && (popc32(pc & g_cu[jc]) & 1)) rh ^= (1U << cal[jc]);
        }
        adj_H[c] = rh;
    }
    for (int ic = 0; ic < nc; ic++) {
        int c = cal[ic];
        uint32_t ru = gprime_cu[ic];
        for (int iu = 0; iu < k; iu++) {
            if ((ru >> iu) & 1U) {
                adj_H[c] |= (1U << uncal[iu]);
                adj_H[uncal[iu]] |= (1U << c);
            }
        }
    }
    for (int iu = 0; iu < k; iu++) {
        int ch = choice[iu];
        uint32_t rab = (CD_A0[ch] ? g_uu[iu] : 0U) ^ (CD_B0[ch] ? (1U << iu) : 0U);
        uint32_t pu = 0, x = rab;
        while (x) {
            int r = __builtin_ctz(x);
            pu ^= M_inv[r];
            x &= x - 1;
        }
        int tu = (pu >> iu) & 1;
        q_idx[uncal[iu]] = CD_T_TO_Q[ch][tu];
        pu &= ~(1U << iu);
        for (int jv = 0; jv < k; jv++) {
            if ((pu >> jv) & 1U) adj_H[uncal[iu]] |= (1U << uncal[jv]);
        }
    }
    int diff = 0;
    for (int i = 0; i < n; i++) if (adj_H[i] != adj[i]) { diff = 1; break; }
    if (!diff) return 0;
    if (mode == 0) return 1;
    return check_signed_lift_c(n, adj, adj_H, q_idx, cal_mask, k, uncal_pos);
}

static int scan_weight_dfs(
    int n, int nc, int k, const uint32_t *adj, uint32_t cal_mask,
    const int *cal, const int *uncal, const int *uncal_pos,
    const uint32_t *g_uu, const uint32_t *g_cu, int *choice,
    int start, int rem, int mode
) {
    if (rem == 0) {
        return test_one_choice(n, nc, k, adj, cal_mask, cal, uncal, uncal_pos, g_uu, g_cu, choice, mode);
    }
    for (int i = start; i <= k - rem; i++) {
        choice[i] = 1;
        if (scan_weight_dfs(n, nc, k, adj, cal_mask, cal, uncal, uncal_pos, g_uu, g_cu, choice, i + 1, rem - 1, mode)) {
            choice[i] = 0; return 1;
        }
        choice[i] = 2;
        if (scan_weight_dfs(n, nc, k, adj, cal_mask, cal, uncal, uncal_pos, g_uu, g_cu, choice, i + 1, rem - 1, mode)) {
            choice[i] = 0; return 1;
        }
        choice[i] = 0;
    }
    return 0;
}

/* Check whether calibrated set cal_mask uniquely identifies G in LC(G):
   mode == 0: lc_axis   (returns 1 if unique, 0 if some H != G is indistinguishable)
   mode == 1: lc_signed (returns 1 if unique, 0 if some H != G is indistinguishable with U_c=I)
   Iterates by increasing Hamming weight w = 1..k so failing sets reject in microseconds. */
int is_cal_set_unique_lc(int n, const uint32_t *adj, uint32_t cal_mask, int mode) {
    for (int v = 0; v < n; v++) {
        if (popc32(adj[v]) >= 2) {
            uint32_t closed = adj[v] | (1U << v);
            if ((closed & cal_mask) == 0) return 0;
        }
    }
    int cal[16], uncal[16], uncal_pos[16];
    int nc = 0, k = 0;
    for (int i = 0; i < n; i++) {
        if ((cal_mask >> i) & 1U) { cal[nc++] = i; uncal_pos[i] = -1; }
        else { uncal_pos[i] = k; uncal[k++] = i; }
    }
    if (k == 0) return 1;

    uint32_t g_uu[16] = {0}, g_cu[16] = {0};
    for (int iu = 0; iu < k; iu++) {
        uint32_t au = adj[uncal[iu]], row = 0;
        for (int jv = 0; jv < k; jv++) if ((au >> uncal[jv]) & 1U) row |= (1U << jv);
        g_uu[iu] = row;
    }
    for (int ic = 0; ic < nc; ic++) {
        uint32_t ac = adj[cal[ic]], row = 0;
        for (int jv = 0; jv < k; jv++) if ((ac >> uncal[jv]) & 1U) row |= (1U << jv);
        g_cu[ic] = row;
    }

    int choice[16] = {0};
    for (int w = 1; w <= k; w++) {
        if (scan_weight_dfs(n, nc, k, adj, cal_mask, cal, uncal, uncal_pos, g_uu, g_cu, choice, 0, w, mode)) {
            return 0;
        }
    }
    return 1;
}

/* Compute exact c_min_lc_axis and c_min_lc_signed for a graph on n <= 12 vertices
   (returns c_min_axis in out[0], best mask in out[1], c_min_signed in out[2], best mask in out[3],
    and count of optimal sets in out[4], out[5]). */
void compute_cmin_lc_exact(int n, const uint32_t *adj, int *out) {
    int best_axis = n, mask_axis = (1 << n) - 1, cnt_axis = 0;
    int best_signed = n, mask_signed = (1 << n) - 1, cnt_signed = 0;
    /* Iterate by increasing popcount k = 0..n */
    int found_axis = 0, found_signed = 0;
    uint32_t limit = 1U << n;
    for (int k = 0; k <= n && !(found_axis && found_signed); k++) {
        for (uint32_t m = 0; m < limit; m++) {
            if (popc32(m) != k) continue;
            if (!found_signed) {
                if (is_cal_set_unique_lc(n, adj, m, 1)) {
                    if (cnt_signed == 0) { best_signed = k; mask_signed = (int)m; }
                    cnt_signed++;
                }
            }
            if (!found_axis) {
                if (is_cal_set_unique_lc(n, adj, m, 0)) {
                    if (cnt_axis == 0) { best_axis = k; mask_axis = (int)m; }
                    cnt_axis++;
                }
            }
        }
        if (cnt_signed > 0) found_signed = 1;
        if (cnt_axis > 0) found_axis = 1;
    }
    out[0] = best_axis;
    out[1] = mask_axis;
    out[2] = best_signed;
    out[3] = mask_signed;
    out[4] = cnt_axis;
    out[5] = cnt_signed;
}
