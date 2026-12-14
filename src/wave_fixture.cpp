// Shuffled circulant, no graph sector or graph inputs.
#include "trajectory.hpp"
#include <algorithm>
#include <iomanip>
#include <numeric>
#include <random>
#include <sys/resource.h>

using namespace qrd;

struct Synthetic {
    std::vector<Hamiltonian::Entry> entries;
    std::size_t n, width;
    Synthetic(int size, int degree, int phase): n(size),width(degree+1) {
        std::vector<int> perm(n),inverse(n);
        std::iota(perm.begin(),perm.end(),0);
        std::mt19937 gen(417);
        std::shuffle(perm.begin(),perm.end(),gen);
        for(int i=0;i<size;i++) inverse[perm[i]]=i;
        for(int i=0;i<size;i++) {
            std::map<int,Complex> weights;
            double diag=0;
            for(int j=1;j<=degree/2;j++) {
                double w=j<=degree/10 ? .5 : 1.;
                Complex z=-std::polar(w,phase*.17*j*j);
                weights[perm[(inverse[i]+j)%size]]=z;
                weights[perm[(inverse[i]+size-j)%size]]=std::conj(z);
                diag+=2*w;
            }
            weights[i]=diag;
            if(weights.size()!=width) throw std::runtime_error("row size");
            for (auto [k,z]:weights) entries.push_back({Mask(k),z});
        }
    }
    std::size_t size() const {return n;}
    auto row(std::size_t i) const {
        return std::span<const Hamiltonian::Entry>(entries).subspan(i*width,width);
    }
    State apply(const State& x) const {
        State y(n);
        for(std::size_t i=0;i<n;i++)
            for(auto [j,z]:row(i)) y[i]+=z*x[j];
        return y;
    }
    void audit() const {
        for(std::size_t i=0;i<n;i++) for(auto [j,z]:row(i)) {
            auto other=row(j);
            auto it=std::lower_bound(other.begin(),other.end(),i,
                [](const auto& a,auto col){return a.column<col;});
            if(it==other.end() || it->column!=i || it->value!=std::conj(z))
                throw std::runtime_error("adjoint mismatch");
        }
    }
};

int main() try {
    std::ios::sync_with_stdio(false);
    int n,root,phase;
    if(!(std::cin>>n>>root>>phase) || (n!=5005 && n!=116280) ||
       root<0 || root>1 || phase<0 || phase>1) return 2;
    auto start=std::chrono::steady_clock::now();
    int bins=n==5005 ? 21 : 65;
    std::vector<int> labels(n);
    std::vector<double> obs(n);
    for(int i=0;i<n;++i) {
        labels[i]=i%bins;
        obs[i]=(labels[i]%4==0) ? .8 : 1.;
    }
    Synthetic h(n,n==5005 ? 38 : 62,phase);
    auto built=std::chrono::steady_clock::now();
    h.audit();
    auto checked=std::chrono::steady_clock::now();
    std::cout<<std::setprecision(17);
    auto t=trajectory(h,root,1.,labels,obs,bins,1);
    rusage usage{};
    if(getrusage(RUSAGE_SELF,&usage)) return 3;
    std::cout<<std::chrono::duration<double>(built-start).count()<<' '
             <<std::chrono::duration<double>(checked-built).count()<<' '
             <<t.forward<<' '<<t.reverse<<' '<<t.reverse_steps<<' '<<usage.ru_maxrss
             <<' '<<root<<' '<<phase<<'\n';
} catch(const std::exception& e) {
    std::cerr<<e.what()<<'\n';
    return 1;
}
