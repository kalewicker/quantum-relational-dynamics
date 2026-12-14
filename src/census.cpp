#include "krylov.hpp"
#include <chrono>
#include <iomanip>
#include <iostream>
#include <queue>
#include <string_view>

using namespace qrd;

// Integrate the diagonal observable exactly within the projected step.
// The real sinc factor gives the time average centered at dt/2.
double integral(const detail::Projection& p, const std::vector<double>& obs, double dt) {
    int m=int(p.basis.size()), info=0;
    char job='V';
    auto d=p.alpha, e=p.beta;
    std::vector<double> z(m*m), work(2*m);
    dstev_(&job,&m,d.data(),e.data(),z.data(),&m,work.data(),&info);
    if (info) throw std::runtime_error("spectral integration failed");
    State kernel(m*m), tmp(m*m), rho(m*m);
    for (int a=0;a<m;++a)
        for (int b=0;b<m;++b) {
            double x=(d[a]-d[b])*dt/2;
            kernel[a*m+b]=z[a*m]*z[b*m]*std::polar(1.,-x)*(x==0 ? 1. : std::sin(x)/x);
        }
    for (int i=0;i<m;++i)
        for (int b=0;b<m;++b)
            for (int a=0;a<m;++a) tmp[i*m+b]+=z[a*m+i]*kernel[a*m+b];
    for (int i=0;i<m;++i)
        for (int j=0;j<m;++j)
            for (int b=0;b<m;++b) rho[i*m+j]+=tmp[i*m+b]*z[b*m+j];
    double sum=0;
    // Subtract the identity to skip connected graphs in the inner products.
    for (std::size_t k=0;k<obs.size();++k) if (obs[k]!=1)
        for (int i=0;i<m;++i) {
            Complex row{};
            for (int j=0;j<m;++j) row+=rho[i*m+j]*std::conj(p.basis[j][k]);
            sum+=(obs[k]-1)*(p.basis[i][k]*row).real();
        }
    return dt*p.scale*p.scale*(1+sum);
}

int main(int argc, char** argv) try {
    std::ios::sync_with_stdio(false);
    std::cout << std::setprecision(17);
    int n, count;
    Model model;
    if (!(std::cin>>n>>model.weights[0]>>model.weights[1]>>model.laplacian>>count)
        || n<4 || n>6 || count<0 || count>21) throw std::invalid_argument("census header");
    const std::string_view mode = argc==1 ? "" : argv[1];
    if (argc!=1) {
        if (argc!=2 || (mode!="--potential" && mode!="--phase" && mode!="--inspect-phase" && mode!="--fine" && mode!="--cell") ||
            !(std::cin>>model.degree>>model.triangle>>model.square))
            throw std::invalid_argument("expected potential and three coefficients");
        if (mode!="--potential" && !(std::cin>>model.eta>>model.gauge))
            throw std::invalid_argument("expected flux and gauge coefficients");
    }
    // A single start still uses the full destination partition.
    int selected = -1;
    if (mode=="--cell" && (!(std::cin>>selected) || selected<0 || selected>=count))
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
        State x(h.size());
        const auto initial=std::polar(1., model.gauge*sector.features(mask).triangles);
        x[root]=initial;
        std::vector<bool> seen(h.size());
        std::queue<Mask> queue;
        queue.push(root);
        seen[root]=true;
        int block=0;
        while (!queue.empty()) {
            ++block;
            auto v=queue.front(); queue.pop();
            for (auto [j,w]:h.row(v)) if (!seen[j]) {seen[j]=true; queue.push(j);}
        }
        double energy=inner(x,h.apply(x)).real(), error=0, average=0;
        int steps=0;
        auto record=[&](int tick,const State& y) {
            std::vector<double> mass(count);
            for (std::size_t i=0;i<y.size();++i) mass[labels[i]]+=std::norm(y[i]);
            std::cout << tick << ' ' << length(y)-1 << ' ' << std::abs(inner(y,h.apply(y))-energy);
            for (double b:mass) std::cout << ' ' << b;
            std::cout << '\n';
        };
        record(0,x);
        for (int tick=0;tick<320;) {
            detail::Projection p(h,x,std::min<int>(40,h.size()));
            int span=8;
            while (span>0 && p.estimate(span/16.)>1e-10*span/320) span/=2;
            if (!span) throw std::runtime_error("step budget exhausted");
            span=std::min(span,160-tick%160);
            error+=p.estimate(span/16.);
            if (tick>=160) average+=integral(p,obs,span/16.)/10;
            for (int j=1;j<=span*refinement;++j) {
                x=p.advance(j/(16.*refinement));
                record(tick*refinement+j,x);
            }
            tick+=span;
            ++steps;
        }
        auto back=evolve(h,x,-20,40,1e-10);
        back.state[root]-=initial;
        std::cout << block << ' ' << steps << ' ' << error << ' ' << average << ' '
                  << length(back.state) << '\n' << std::flush;
    }
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
