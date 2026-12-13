#include "hamiltonian.hpp"
#include <iomanip>
#include <iostream>
#include <random>

// Independent Python tests decode each row by graph mask, not by native rank.
int main() {
    std::cout << std::setprecision(17);
    std::mt19937 engine(417);
    std::normal_distribution<double> draw;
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
        qrd::MatrixFree op(sector,model);
        if (op.apply(x) != y) return 3;
        auto a = x, b = x;
        for (auto& z : a) z = {draw(engine),draw(engine)};
        for (auto& z : b) z = {draw(engine),draw(engine)};
        auto ha = op.apply(a), hb = op.apply(b);
        qrd::Complex lhs{}, rhs{};
        for (std::size_t i=0; i<h.size(); ++i) {
            lhs += std::conj(a[i])*hb[i];
            rhs += std::conj(ha[i])*b[i];
        }
        if (std::abs(lhs-rhs) > 1e-10*std::max({1.,std::abs(lhs),std::abs(rhs)})) {
            std::cerr << "adjoint mismatch at " << n << ',' << m << '\n';
            return 4;
        }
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
