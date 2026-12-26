// Independent exhaustive stabilizer calculation. No graph transformation
// formula, dominance pruning or phase tables from calibration.c are used.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
extern "C" {
uint32_t canonical_mask_n8(int, uint32_t);
void compute_cmin_lc_exact(int,const uint32_t*,int*);
int is_cal_set_unique_lc(int,const uint32_t*,uint32_t,int);
}
using Graph=array<uint32_t,8>;
using Result=array<int,6>;
struct Row { unsigned x,z,p; }; // i^p X^x Z^z
static int bits(unsigned x) { return __builtin_popcount(x); }

static Result independent(int n, const Graph &g) {
    const unsigned end=1u<<n;
    bool bad[2][256]={};
    unsigned hx[256];
    int bases=1;
    for(int i=0;i<n;i++) bases*=3;
    for(int code=1;code<bases;code++) {
        // I, H and HS give the three possible X rows at each site.
        unsigned had=0,phase=0;
        for(int t=code,i=0;t;t/=3,i++) {
            if(t%3) had |= 1u<<i;
            if(t%3==2) phase |= 1u<<i;
        }
        Row a[8];
        for(int i=0;i<n;i++) {
            unsigned x=1u<<i,z=g[i]^(phase&x);
            unsigned flip=(x^z)&had;
            a[i]={x^flip,z^flip,(phase&x)?3u:0u}; // HS takes X to -Y
        }
        bool invertible=true;
        for(int i=0;i<n;i++) {
            int k=i;
            while(k<n && !(a[k].x>>i&1)) ++k;
            if(k==n) { invertible=false; break; }
            swap(a[i],a[k]);
            for(int j=0;j<n;j++) if(j!=i && (a[j].x>>i&1)) {
                a[j].p+=a[i].p+2*bits(a[j].z&a[i].x);
                a[j].x^=a[i].x;
                a[j].z^=a[i].z;
            }
        }
        if(!invertible) continue;
        unsigned moved=had, signs=0;
        bool changed=false;
        for(int i=0;i<n;i++) {
            // The only remaining binary choice is an output S to clear a loop.
            if(a[i].z>>i&1) {
                a[i].z^=1u<<i;
                a[i].p++;
                moved|=1u<<i;
            }
            assert(!(a[i].p&1));
            signs|=((a[i].p>>1)&1)<<i;
            changed|=a[i].z!=g[i];
        }
        if(!changed) continue;
        unsigned fixed=(end-1)^moved;
        bad[0][fixed]=true;
        if(bad[1][fixed]) continue;
        // For any output X correction x, the unique Z correction is signs XOR Hx.
        hx[0]=0;
        for(unsigned x=0;x<end;x++) {
            if(x) hx[x]=hx[x&(x-1)]^a[__builtin_ctz(x)].z;
            unsigned clean=fixed & ~(x | (signs^hx[x]));
            bad[1][clean]=true;
            if(clean==fixed) break;
        }
    }
    Result r{};
    for(int mode=0;mode<2;mode++) {
        // Any subset of a failed calibration set fails too.
        for(unsigned m=end-1;m>0;m--) if(bad[mode][m])
            for(unsigned t=m;t;t&=t-1) bad[mode][m^(t&-t)]=true;
        int best=n+1;
        for(unsigned m=0;m<end;m++) if(!bad[mode][m]) {
            if(bits(m)<best) {
                best=bits(m); r[2*mode]=best; r[2*mode+1]=m; r[4+mode]=0;
            }
            if(bits(m)==best) r[4+mode]++;
        }
    }
    return r;
}

static Graph decode(int n,unsigned mask) {
    Graph g{};
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++,mask>>=1)
        if(mask&1) {g[i]|=1u<<j; g[j]|=1u<<i;}
    return g;
}

static unsigned encode(int n,const Graph &g, const int *order) {
    unsigned result=0,bit=1;
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++,bit<<=1)
        if(g[order[i]]>>order[j]&1) result|=bit;
    return result;
}

// Independent duplicate check by brute force within equal degree classes.
static unsigned degree_key(int n,const Graph &g,int *order,int start=0) {
    if(start==n) return encode(n,g,order);
    int stop=start+1;
    while(stop<n && bits(g[order[stop]])==bits(g[order[start]])) stop++;
    unsigned best=~0u;
    do {best=min(best,degree_key(n,g,order,stop));}
    while(next_permutation(order+start,order+stop));
    return best;
}

static Result check(int n,const Graph &g) {
    Result r{};
    compute_cmin_lc_exact(n,g.data(),r.data());
    auto other=independent(n,g);
    if(r!=other) {
        cerr<<"Mismatch at n="<<n<<" adjacency rows:";
        for(auto row:g) cerr<<" "<<row;
        cerr<<endl;
        exit(1);
    }
    return r;
}

int main() {
    Graph ring={34,5,10,20,40,17};
    assert((check(6,ring)==Result{4,23,3,21,9,2}));
    assert(!is_cal_set_unique_lc(6,ring.data(),21,0));
    assert(is_cal_set_unique_lc(6,ring.data(),21,1));
    int expected[]={0,1,1,2,6,21,112,853,11117};
    int identity[]={0,1,2,3,4,5,6,7};
    set<unsigned> prev{1};
    ofstream rows("graphs.csv");
    rows.exceptions(ios::badbit|ios::failbit);
    rows<<"vertices,edges,axis,axis_mask,signed,signed_mask,axis_sets,signed_sets\n";
    cout<<"vertices,saved_0,saved_1,saved_2,saved_3"<<endl;
    for(int n=3;n<=8;n++) {
        set<unsigned> graphs,keys;
        for(unsigned m:prev) {
            Graph g=decode(n-1,m);
            for(unsigned neighbors=1;neighbors<(1u<<(n-1));neighbors++) {
                Graph h=g;
                h[n-1]=neighbors;
                for(int i=0;i<n-1;i++) if(neighbors>>i&1) h[i]|=1u<<(n-1);
                graphs.insert(canonical_mask_n8(n,encode(n,h,identity)));
            }
        }
        assert(int(graphs.size())==expected[n]);
        int hist[4]={};
        for(unsigned m:graphs) {
            Graph g=decode(n,m);
            int order[8];
            copy(identity,identity+n,order);
            stable_sort(order,order+n,[&](int a,int b){return bits(g[a])<bits(g[b]);});
            unsigned key=degree_key(n,g,order);
            assert(keys.insert(key).second);
            unsigned seen=1;
            for(int j=0;j<n;j++) for(int i=0;i<n;i++) if(seen>>i&1) seen|=g[i];
            assert(seen==(1u<<n)-1);
            auto r=check(n,g);
            int delta=r[0]-r[2];
            assert(delta>=0 && delta<=3);
            hist[delta]++;
            rows<<n<<','<<m;
            for(int x:r) rows<<','<<x;
            rows<<'\n';
            if(keys.size()%500==0) {rows.flush(); cerr<<n<<" "<<keys.size()<<endl;}
        }
        rows.flush();
        cout<<n;
        for(int count:hist) cout<<','<<count;
        cout<<endl;
        prev.swap(graphs);
    }
}
