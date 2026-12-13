#include "spectrum.hpp"
#include <iomanip>
#include <iostream>

int main() try {
    int n,m,count,capacity,restarts;
    unsigned seed;
    qrd::Model model;
    if (!(std::cin >> n >> m >> count >> capacity >> restarts >> seed
                   >> model.weights[0] >> model.weights[1] >> model.weights[2]
                   >> model.degree >> model.triangle >> model.square
                   >> model.laplacian >> model.eta) || n>5)
        throw std::invalid_argument("invalid spectrum fixture");
    qrd::Hamiltonian h(qrd::Sector(n,m),model);
    auto spectrum = qrd::lowest(h,count,capacity,restarts,seed);
    auto g = qrd::ground(spectrum);
    std::cout << std::setprecision(17) << spectrum.restarts << ' ' << spectrum.matvecs
              << ' ' << g.multiplicity << ' ' << g.gap << '\n';
    for (double p : g.probabilities) std::cout << p << ' ';
    std::cout << '\n';
    for (const auto& pair : spectrum.pairs) {
        std::cout << pair.energy << ' ' << pair.residual;
        for (auto z : pair.vector) std::cout << ' ' << z.real() << ' ' << z.imag();
        std::cout << '\n';
    }
} catch (const std::exception& e) {
    std::cerr << "NUMERICAL_FAIL: " << e.what() << '\n';
    return 1;
}
