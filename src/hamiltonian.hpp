#pragma once
#include "graph.hpp"
#include <array>
#include <cmath>
#include <complex>
#include <map>
#include <span>

namespace qrd {
using Complex = std::complex<double>;

struct Model {
    std::array<double,3> weights{1, .5, 0};
    double degree = 0, triangle = 0, square = 0;
    bool laplacian = true;
    double eta = 0;
    double gauge = 0; // rephase each graph by exp(i gauge * triangles)
};

// Cache per-graph features but regenerate transitions on each application.
class MatrixFree {
    Sector sector;
    Model model;
    std::vector<Features> features;
public:
    MatrixFree(const Sector& sector, const Model& model) : sector(sector), model(model) {
        if (sector.size() > 5005) throw std::length_error("small sector backend limit");
        for (double w : model.weights)
            if (!std::isfinite(w) || w < 0) throw std::invalid_argument("invalid kinetic weight");
        for (double v : {model.degree, model.triangle, model.square, model.eta, model.gauge})
            if (!std::isfinite(v)) throw std::invalid_argument("nonfinite parameter");

        features.reserve(sector.size());
        for (Mask i=0; i<sector.size(); ++i)
            features.push_back(sector.features(sector.unrank(i)));
    }

    std::size_t size() const { return features.size(); }

    template<class Emit> void visit_row(Mask i, Emit emit) const {
        if (i >= size()) throw std::out_of_range("Hamiltonian row");
        const auto& target = features[i];
        double diagonal = model.degree * target.degree_penalty
                        + model.triangle * target.triangles + model.square * target.squares;
        std::map<Mask,double> weights;
        sector.moves(sector.unrank(i), [&](int rule, Mask g) {
            double w = model.weights[rule-1];
            if (w != 0) weights[sector.rank(g)] += w;
        });
        // Use the unphased row sum, including overlapping R1 and R3 instances.
        if (model.laplacian)
            for (const auto& item : weights) diagonal += item.second;
        weights[i] = diagonal;
        for (auto [j,w] : weights) {
            if (!w) continue;
            const auto& source = features[j];
            double angle = model.eta * (source.triangles * target.wedges
                                       - target.triangles * source.wedges)
                         + model.gauge * (target.triangles - source.triangles);
            if (!std::isfinite(w) || !std::isfinite(angle))
                throw std::overflow_error("nonfinite Hamiltonian entry");
            emit(j, i == j ? Complex(w) : -std::polar(w, angle));
        }
    }

    std::vector<Complex> apply(std::span<const Complex> x) const {
        if (x.size() != size()) throw std::invalid_argument("state dimension");
        std::vector<Complex> y(size());
        for (Mask i=0; i<size(); ++i)
            visit_row(i, [&](Mask j, Complex h) { y[i] += h*x[j]; });
        return y;
    }
};

// CSR for the small exact sectors. Larger sectors require separate preflight.
class Hamiltonian {
public:
    struct Entry { Mask column; Complex value; };

    Hamiltonian(const Sector& sector, const Model& model) {
        MatrixFree op(sector,model);
        for (Mask i=0; i<op.size(); ++i) {
            op.visit_row(i, [&](Mask j, Complex h) { entries.push_back({j,h}); });
            offsets.push_back(entries.size());
        }
    }

    std::size_t size() const { return offsets.size()-1; }
    std::span<const Entry> row(std::size_t i) const {
        if (i >= size()) throw std::out_of_range("Hamiltonian row");
        return std::span<const Entry>(entries).subspan(offsets[i], offsets[i+1]-offsets[i]);
    }
    std::vector<Complex> apply(std::span<const Complex> x) const {
        if (x.size() != size()) throw std::invalid_argument("state dimension");
        std::vector<Complex> y(size());
        for (std::size_t i=0; i<size(); ++i)
            for (auto [j,h] : row(i)) y[i] += h*x[j];
        return y;
    }
private:
    std::vector<std::size_t> offsets{0};
    std::vector<Entry> entries;
};
}
