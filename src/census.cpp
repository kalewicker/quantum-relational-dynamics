#include "trajectory.hpp"
#include "stabilizer.hpp"
#include <chrono>
#include <iomanip>
#include <iostream>
#include <queue>
#include <string_view>

using namespace qrd;

int main(int argc, char** argv) try {
    std::ios::sync_with_stdio(false);
    std::cout << std::setprecision(17);
    int n, count;
    Model model;
    if (!(std::cin>>n>>model.weights[0]>>model.weights[1]>>model.laplacian>>count)
        || n<4 || n>6 || count<0 || count>21) throw std::invalid_argument("census header");
    const std::string_view mode = argc==1 ? "" : argv[1];
    const bool reduced = mode=="--reduced" || mode=="--inspect-reduced";
    if (argc!=1) {
        if (argc!=2 || (mode!="--potential" && mode!="--phase" && mode!="--inspect-phase" && mode!="--fine" && mode!="--cell" && !reduced) ||
            !(std::cin>>model.degree>>model.triangle>>model.square))
            throw std::invalid_argument("expected potential and three coefficients");
        if (mode!="--potential" && !(std::cin>>model.eta>>model.gauge))
            throw std::invalid_argument("expected flux and gauge coefficients");
    }
    // A single start still uses the full destination partition.
    int selected = -1;
    if ((mode=="--cell" || reduced) && (!(std::cin>>selected) || selected<0 || selected>=count))
        throw std::invalid_argument("invalid cell index");
    const int refinement = mode=="--fine" ? 16 : 1;
    Sector sector(n,n);
    Hamiltonian h(sector,model);
    if (mode=="--inspect-phase") {
        for (std::size_t i=0;i<h.size();++i)
            for (auto [j,z]:h.row(i))
                std::cout << i << ' ' << j << ' ' << z.real() << ' ' << z.imag() << '\n';
        return 0;
    }
    if (!count) {
        State x(h.size(),1.);
        x[0]=2.;
        auto start=std::chrono::steady_clock::now();
        for (int i=0;i<100;++i) { x=h.apply(x); for (auto& v:x) v*=.02; }
        std::cout << std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()/100
                  << ' ' << length(x) << '\n';
        return 0;
    }
    std::vector<int> labels(h.size());
    std::vector<double> obs(h.size());
    for (std::size_t i=0;i<h.size();++i) {
        Mask mask;
        if (!(std::cin>>mask>>labels[i]>>obs[i]) || mask!=sector.unrank(i)
            || labels[i]<0 || labels[i]>=count || !(obs[i]>0 && obs[i]<=1))
            throw std::invalid_argument("census mapping");
    }
    for (int id=0;id<count;++id) {
        Mask mask;
        if (!(std::cin>>mask)) throw std::invalid_argument("missing representative");
        auto root=sector.rank(mask);
        if (labels[root]!=id) throw std::invalid_argument("wrong orbit");
        if (selected>=0 && id!=selected) continue;
        const auto initial=std::polar(1., model.gauge*sector.features(mask).triangles);
        if (!reduced) {
            trajectory(h,root,initial,labels,obs,count,refinement);
            continue;
        }
        Stabilizer s(sector,n,root);
        Reduced b(h,s);
        std::vector<int> destination;
        std::vector<double> observable;
        for (auto i:s.representative) {
            destination.push_back(labels[i]);
            observable.push_back(obs[i]);
        }
        for (Mask i=0;i<h.size();i++)
            if (labels[i]!=destination[s.block[i]] || obs[i]!=observable[s.block[i]])
                throw std::runtime_error("observable varies within block");
        if (mode=="--inspect-reduced") {
            for (auto a:s.block) std::cout<<a<<' ';
            std::cout<<'\n';
            for (Mask i=0;i<b.size();i++) for(auto [j,z]:b.row(i))
                std::cout<<i<<' '<<j<<' '<<z.real()<<' '<<z.imag()<<'\n';
        } else {
            trajectory(b,s.block[root],initial,destination,observable,count,refinement);
            std::cout<<s.order<<' '<<b.size()<<' '<<b.intertwining<<' '<<b.hermitian<<'\n';
        }
    }
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
