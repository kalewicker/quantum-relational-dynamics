#pragma once
#include "krylov.hpp"
#include <chrono>
#include <iostream>
#include <queue>

namespace qrd {
// Integrate the diagonal observable exactly within the projected step.
// The real sinc factor gives the time average centered at dt/2.
inline double integral(const detail::Projection& p, const std::vector<double>& obs, double dt) {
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

struct Timing {
    double forward, reverse;
    int reverse_steps;
};

template<class Operator>
Timing trajectory(const Operator& h, Mask root, Complex initial,
                  const std::vector<int>& labels, const std::vector<double>& obs,
                  int count, int refinement) {
    auto start=std::chrono::steady_clock::now();
    State x(h.size());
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
    auto forward_done=std::chrono::steady_clock::now();
    auto back=evolve(h,x,-20,40,1e-10);
    back.state[root]-=initial;
    std::cout << block << ' ' << steps << ' ' << error << ' ' << average << ' '
              << length(back.state) << '\n' << std::flush;
    return {std::chrono::duration<double>(forward_done-start).count(),
            std::chrono::duration<double>(std::chrono::steady_clock::now()-forward_done).count(),
            back.steps};
}
}
