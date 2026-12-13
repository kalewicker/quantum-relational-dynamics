#pragma once
#include "hamiltonian.hpp"
#include <limits>

// LP64 LAPACK, Fortran column-major eigenvectors.
extern "C" void dstev_(char*, int*, double*, double*, double*, int*, double*, int*);

namespace qrd {
using State = std::vector<Complex>;

struct Evolution {
    State state;
    int steps = 0;
    int splits = 0;
    int matvecs = 0;
    double estimated_error = 0;
};

inline Complex inner(const State& x, const State& y) {
    if (x.size()!=y.size()) throw std::invalid_argument("inner product dimensions");
    Complex s{};
    for (std::size_t i=0; i<x.size(); ++i) s += std::conj(x[i])*y[i];
    return s;
}

inline double length(const State& x) {
    double norm = std::sqrt(inner(x,x).real());
    if (!std::isfinite(norm)) throw std::runtime_error("nonfinite vector norm");
    return norm;
}

namespace detail {
struct Projection {
    std::vector<State> basis;
    std::vector<double> alpha, beta; // final beta is the residual coupling
    double scale;

    template<class Operator>
    Projection(const Operator& h, const State& x, int limit) : scale(length(x)) {
        if (scale == 0) throw std::invalid_argument("zero state");
        State q = x;
        for (auto& v : q) v /= scale;
        for (int j=0; j<limit; ++j) {
            basis.push_back(std::move(q));
            State r = h.apply(basis.back());
            if (r.size()!=x.size()) throw std::invalid_argument("operator dimensions");
            const double a = inner(basis.back(), r).real();
            alpha.push_back(a);
            for (std::size_t i=0; i<x.size(); ++i) {
                r[i] -= a*basis[j][i];
                if (j) r[i] -= beta.back()*basis[j-1][i];
            }
            // Two passes keep near-degenerate directions orthogonal.
            for (int pass=0; pass<2; ++pass)
                for (const auto& v : basis) {
                    Complex c = inner(v,r);
                    for (std::size_t i=0; i<x.size(); ++i) r[i] -= c*v[i];
                }
            double b = length(r);
            beta.push_back(b);
            if (b <= std::numeric_limits<double>::epsilon()*(1+std::abs(a))) break;
            for (auto& v : r) v /= b;
            q = std::move(r);
        }
    }

    double estimate(double dt) const {
        // Integrate the last-coordinate defect. Each successive tail in the
        // tridiagonal chain needs one more coupling and time integral.
        long double product = scale;
        for (std::size_t i=0; i<beta.size(); ++i)
            product *= static_cast<long double>(beta[i])*std::abs(dt)/(i+1);
        return double(std::min(product, static_cast<long double>(scale)*beta.back()*std::abs(dt)));
    }

    State advance(double dt) const {
        int m = int(alpha.size()), info = 0;
        auto d = alpha, e = beta;
        std::vector<double> z(m*m), work(2*m);
        char job = 'V';
        dstev_(&job, &m, d.data(), e.data(), z.data(), &m, work.data(), &info);
        if (info) throw std::runtime_error("LAPACK dstev failed");
        State y(basis.front().size());
        for (int j=0; j<m; ++j) {
            Complex c{};
            for (int k=0; k<m; ++k)
                c += z[k*m+j]*z[k*m]*std::polar(1., -dt*d[k]);
            for (std::size_t i=0; i<y.size(); ++i) y[i] += scale*c*basis[j][i];
        }
        return y;
    }
};
} // namespace detail

template<class Operator>
Evolution evolve(const Operator& h, State x, double time, int dimension=32,
                 double tolerance=1e-10, int max_steps=4096) {
    if (x.size()!=h.size() || dimension<1 || dimension>256 || max_steps<1 ||
        !std::isfinite(time) || !std::isfinite(tolerance) || tolerance<=0)
        throw std::invalid_argument("invalid evolution parameters");
    const double initial = length(x);
    if (!initial) throw std::invalid_argument("zero state");
    Evolution out{std::move(x)};
    if (!time) return out;
    // Remaining time is a count of equal steps. Reuse the current projection
    // on subdivision, then rebuild at each new state. Never renormalize.
    int remaining = 1, parts = 1;
    while (remaining) {
        detail::Projection p(h, out.state, std::min(dimension, int(h.size())));
        out.matvecs += int(p.basis.size());
        while (!(p.estimate(time/parts) <= tolerance/parts)) {
            if (parts > max_steps/2)
                throw std::runtime_error("Krylov subdivision limit exceeded");
            remaining *= 2;
            parts *= 2;
            ++out.splits;
        }
        out.estimated_error += p.estimate(time/parts);
        out.state = p.advance(time/parts);
        if (std::abs(length(out.state)-initial) > 1e-9*initial)
            throw std::runtime_error("Krylov norm drift");
        ++out.steps;
        --remaining;
    }
    return out;
}
}
