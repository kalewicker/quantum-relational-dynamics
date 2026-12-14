// Synthetic memory and Lanczos workload only. No graph sector or census input.
#include "krylov.hpp"
#include <chrono>
#include <iomanip>
#include <iostream>
#include <random>

using namespace qrd;

struct Ring {
    std::vector<Hamiltonian::Entry> entries;
    std::size_t n, width;
    Ring(std::size_t n, int degree) : n(n), width(degree+1) {
        entries.reserve(n*width);
        for (std::size_t i=0;i<n;i++) {
            entries.push_back({i,double(degree)});
            for(int j=1;j<=degree/2;++j) {
                auto w = std::polar(1.,.17*j);
                entries.push_back({(i+j)%n,-w});
                entries.push_back({(i+n-j)%n,-std::conj(w)});
            }
        }
    }
    std::size_t size() const {return n;}
    State apply(const State& x) const {
        State y(n);
        for(std::size_t i=0;i<n;++i)
            for(std::size_t j=i*width;j<(i+1)*width;++j)
                y[i]+=entries[j].value*x[entries[j].column];
        return y;
    }
};

int main() {
    static_assert(sizeof(Hamiltonian::Entry)==24);
    int n, degree;
    if(!(std::cin>>n>>degree) || (n!=5005 && n!=116280) ||
        degree<2 || degree>100 || degree%2) return 2;
    Ring h(n,degree);
    State x(n);
    std::mt19937 gen(417);
    std::normal_distribution<double> normal;
    for(auto& z:x) z={normal(gen),normal(gen)};
    auto norm=length(x);
    for(auto& z:x) z/=norm;
    std::cout<<std::setprecision(17);
    for(int rep=0;rep<4;++rep) {
        auto start=std::chrono::steady_clock::now();
        detail::Projection p(h,x,40);
        if(p.basis.size()!=40) return 3;
        double check=0;
        for(int tick=1;tick<=8;++tick) {
            auto state=p.advance(tick/16.);
            if(std::abs(length(state)-1)>1e-9) return 4;
            check+=length(h.apply(state));
        }
        auto seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<seconds<<' '<<check<<'\n'<<std::flush;
    }
}
