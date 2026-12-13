#pragma once
#include <algorithm>
#include <bit>
#include <cstdint>
#include <stdexcept>
#include <utility>
#include <vector>

namespace qrd {
using Mask = std::uint64_t;

// Up to 55 edge slots (N <= 11). Intermediate products fit uint64_t.
constexpr Mask choose(int n, int k) {
    if (k < 0 || n < k) return 0;
    Mask c = 1;
    for (int i = 1; i <= std::min(k, n-k); ++i)
        c = c * (n-i+1) / i;
    return c;
}

struct Features {
    int triangles = 0;
    int squares = 0;
    int wedges = 0;
    double degree_penalty = 0;
};

class Sector {
    int n, m;
    std::vector<std::pair<int,int>> edges;
    Mask slots[11][11]{};
public:
    Sector(int vertices, int count) : n(vertices), m(count) {
        if (n < 2 || n > 11 || m < 0 || m > n*(n-1)/2)
            throw std::invalid_argument("unsupported sector");
        for (int i=0; i<n; ++i)
            for (int j=i+1; j<n; ++j) {
                slots[i][j] = slots[j][i] = Mask{1} << edges.size();
                edges.emplace_back(i,j);
            }
    }
    Mask size() const { return choose(edges.size(), m); }
    Mask rank(Mask g) const {
        if (std::popcount(g) != m || (g >> edges.size()))
            throw std::invalid_argument("graph outside sector");
        Mask result = 0;
        int k = 1;
        for (; g; g &= g-1) result += choose(std::countr_zero(g), k++);
        return result;
    }
    Mask unrank(Mask index) const {
        if (index >= size()) throw std::out_of_range("state index");
        Mask g = 0;
        int e = int(edges.size())-1;
        for (int k=m; k>0; --k) {
            while (choose(e,k) > index) --e;
            g |= Mask{1} << e;
            index -= choose(e--,k);
        }
        return g;
    }
    Features features(Mask g) const {
        rank(g);
        unsigned neighbors[11]{};
        for (Mask left=g; left; left &= left-1) {
            auto [a,b] = edges[std::countr_zero(left)];
            neighbors[a] |= 1u << b;
            neighbors[b] |= 1u << a;
        }
        Features f;
        for (int v=0; v<n; ++v) {
            const int d = std::popcount(neighbors[v]);
            const double deviation = d - 2.0*m/n;
            f.degree_penalty += deviation*deviation;
            f.wedges += d*(d-1)/2;
        }
        for (auto [a,b] : edges) {
            const int common = std::popcount(neighbors[a] & neighbors[b]);
            if (g & slots[a][b]) f.triangles += common;
            f.squares += common*(common-1)/2;
        }
        f.triangles /= 3; // three choices of base edge
        f.squares /= 2;   // two choices of opposite pair, even with chords
        return f;
    }

    // Emit rule instances separately even when R1 and R3 share a target.
    template<class Emit> void moves(Mask g, Emit emit) const {
        rank(g);
        for (Mask left=g; left; left &= left-1) {
            auto [a,b] = edges[std::countr_zero(left)];
            Mask rest = g ^ slots[a][b];
            for (int u : {a,b}) {
                int v = u == a ? b : a;
                for (int w=0; w<n; ++w) {
                    Mask add = slots[u][w];
                    if (!add || (g & add)) continue;
                    emit(1, rest | add);
                    if (rest & slots[v][w]) emit(3, rest | add);
                }
            }
            for (Mask right=left & (left-1); right; right &= right-1) {
                auto [c,d] = edges[std::countr_zero(right)];
                if (a==c || a==d || b==c || b==d) continue;
                for (Mask add : {slots[a][c]|slots[b][d], slots[a][d]|slots[b][c]})
                    if (!(g & add)) emit(2, (rest ^ slots[c][d]) | add);
            }
        }
    }
};
}
