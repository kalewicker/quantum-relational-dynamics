#include "hamiltonian.hpp"
#include <iomanip>
#include <iostream>

// Independent Python tests decode each row by graph mask, not by native rank.
int main() {
    std::cout << std::setprecision(17);
    int n, m;
    qrd::Model model;
    while (std::cin >> n >> m) {
        for (auto& w : model.weights) if (!(std::cin >> w)) return 2;
        if (!(std::cin >> model.degree >> model.triangle >> model.square
                       >> model.laplacian >> model.eta)) return 2;
        qrd::Sector sector(n,m);
        qrd::Hamiltonian h(sector,model);
        std::vector<qrd::Complex> x(h.size());
        for (std::size_t i=0; i<h.size(); ++i)
            x[i] = {double(i%7)-3, double(i%11)-5};
        auto y = h.apply(x);
        for (std::size_t i=0; i<h.size(); ++i) {
            auto mask = sector.unrank(i);
            auto f = sector.features(mask);
            std::cout << mask << ' ' << f.triangles << ' ' << f.squares << ' '
                      << f.wedges << ' ' << f.degree_penalty << ' '
                      << y[i].real() << ' ' << y[i].imag();
            for (auto [j,z] : h.row(i))
                std::cout << ' ' << j << ' ' << z.real() << ' ' << z.imag();
            std::cout << '\n';
        }
    }
    return std::cin.eof() ? 0 : 2;
}
