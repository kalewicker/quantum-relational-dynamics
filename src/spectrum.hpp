#pragma once
#include "krylov.hpp"
#include <random>

// LP64 LAPACK, Hermitian eigendecomposition of the small projected operator.
extern "C" void zheev_(char*, char*, int*, qrd::Complex*, int*, double*,
                       qrd::Complex*, int*, double*, int*);

namespace qrd {
struct Eigenpair {
    double energy, residual;
    State vector;
};

struct Spectrum {
    std::vector<Eigenpair> pairs;
    int restarts = 0;
    int matvecs = 0;
};

namespace detail {
using Block = std::vector<State>;

inline bool append_direction(Block& q, State x) {
    const double scale = length(x);
    for (int pass=0; pass<2; ++pass)
        for (const auto& v : q) {
            const Complex c = inner(v,x);
            for (std::size_t i=0; i<x.size(); ++i) x[i] -= c*v[i];
        }
    const double norm = length(x);
    if (norm <= 64*std::numeric_limits<double>::epsilon()*scale) return false;
    for (auto& z : x) z /= norm;
    q.push_back(std::move(x));
    return true;
}

// Retain a block of Ritz vectors so a repeated eigenvalue can have several
// independent directions. Use the full projected matrix after restart.
inline std::vector<Eigenpair> ritz(const Block& q, const Block& hq, int count) {
    int m = int(q.size()), info = 0, lwork = 32*m;
    State a(m*m), work(lwork);
    std::vector<double> d(m), real_work(3*m);
    for (int j=0; j<m; ++j)
        for (int i=0; i<=j; ++i)
            a[j*m+i] = inner(q[i],hq[j]);
    char vectors = 'V', upper = 'U';
    zheev_(&vectors,&upper,&m,a.data(),&m,d.data(),work.data(),&lwork,real_work.data(),&info);
    if (info) throw std::runtime_error("LAPACK zheev failed");
    std::vector<Eigenpair> pairs;
    for (int k=0; k<count; ++k) {
        State v(q.front().size());
        for (int j=0; j<m; ++j)
            for (std::size_t i=0; i<v.size(); ++i) v[i] += a[k*m+j]*q[j][i];
        pairs.push_back({d[k],0,std::move(v)});
    }
    return pairs;
}
} // namespace detail

// Fully reorthogonalized, thick-restarted block Krylov iteration for Hermitian H.
// A converged residual certifies a pair, not that no lower levels were missed.
template<class Operator>
Spectrum lowest(const Operator& h, int count, int capacity, int max_restarts,
                unsigned seed, double tolerance=1e-10) {
    if (count<1 || capacity<count || capacity>256 || capacity>int(h.size()) ||
        (capacity==count && capacity<int(h.size())) || max_restarts<0 ||
        !std::isfinite(tolerance) || tolerance<=0)
        throw std::invalid_argument("invalid eigensolver budget");
    std::mt19937 rng(seed);
    std::normal_distribution<double> draw;
    detail::Block q;
    for (int k=0; k<count; ++k) {
        State v(h.size());
        for (auto& z : v) z = {draw(rng),draw(rng)};
        if (!detail::append_direction(q,std::move(v)))
            throw std::runtime_error("rank deficient starting block");
    }
    Spectrum result;
    for (;;) {
        detail::Block hq;
        for (std::size_t j=0; j<q.size(); ++j) {
            hq.push_back(h.apply(q[j]));
            ++result.matvecs;
            if (int(q.size())<capacity) detail::append_direction(q,hq.back());
        }
        result.pairs = detail::ritz(q,hq,count);
        bool converged = true;
        for (auto& pair : result.pairs) {
            State r = h.apply(pair.vector);
            ++result.matvecs;
            for (std::size_t i=0; i<r.size(); ++i) r[i] -= pair.energy*pair.vector[i];
            pair.residual = length(r);
            if (pair.residual > tolerance*std::max(1.,std::abs(pair.energy))) converged = false;
        }
        if (converged) return result;
        if (result.restarts == max_restarts)
            throw std::runtime_error("eigensolver restart limit exceeded");
        ++result.restarts;
        // Expand unconverged directions first when the capacity leaves fewer
        // than count free slots. An energy-sorted restart can otherwise stall.
        std::stable_sort(result.pairs.begin(), result.pairs.end(),
                         [](const auto& a, const auto& b) { return a.residual>b.residual; });
        q.clear();
        for (auto& pair : result.pairs)
            if (!detail::append_direction(q,std::move(pair.vector)))
                throw std::runtime_error("rank deficient restart");
    }
}

struct GroundEstimate {
    std::size_t multiplicity;
    double gap;
    std::vector<double> probabilities;
};

// A partial spectrum must bracket the ground cluster with a separated level.
// A fully degenerate complete spectrum has no excitation gap to report.
inline GroundEstimate ground(const Spectrum& s, double resolution=1e-8) {
    if (s.pairs.empty() || !std::isfinite(resolution) || resolution<=0)
        throw std::invalid_argument("invalid ground estimate");
    const auto& first = s.pairs.front();
    GroundEstimate g{0,std::numeric_limits<double>::quiet_NaN(),std::vector<double>(first.vector.size())};
    for (const auto& pair : s.pairs) {
        const double delta = pair.energy-first.energy;
        const double uncertainty = first.residual+pair.residual;
        if (delta-uncertainty>resolution) {
            g.gap = delta;
            break;
        }
        if (delta+uncertainty>=resolution)
            throw std::runtime_error("unresolved ground cluster boundary");
        ++g.multiplicity;
        for (std::size_t i=0; i<g.probabilities.size(); ++i)
            g.probabilities[i] += std::norm(pair.vector[i]);
    }
    if (g.multiplicity==s.pairs.size() && g.multiplicity<first.vector.size())
        throw std::runtime_error("unbracketed ground cluster");
    for (double& p : g.probabilities) p /= g.multiplicity;
    return g;
}
}
