#include "graph.hpp"
#include <iostream>

int main() {
    for (int n=2; n<=5; ++n) {
        for (int m=0; m<=n*(n-1)/2; ++m) {
            qrd::Sector sector(n,m);
            for (qrd::Mask i=0; i<sector.size(); ++i) {
                auto g = sector.unrank(i);
                if (sector.rank(g) != i) return 1;
                std::cout << n << ' ' << m << ' ' << i << ' ' << g;
                sector.moves(g, [&](int rule, qrd::Mask h) {
                    std::cout << ' ' << rule << ':' << h;
                });
                std::cout << '\n';
            }
        }
    }
}
