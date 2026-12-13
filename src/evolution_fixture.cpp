#include "krylov.hpp"
#include <iomanip>
#include <iostream>

// Tiny engineering fixtures only. Input and output use native combinadic order.
int main() try {
    int n, m, dimension, cap;
    double time, tolerance;
    qrd::Model model;
    if (!(std::cin >> n >> m >> time >> dimension >> tolerance >> cap
                   >> model.laplacian >> model.eta) || n > 5)
        throw std::invalid_argument("invalid fixture");
    model.weights = {1,.5,.25};
    model.degree = .5;
    model.triangle = -.25;
    model.square = .75;
    bool matrix_free;
    if (!(std::cin >> matrix_free)) throw std::invalid_argument("missing backend");
    qrd::Sector sector(n,m);
    qrd::State state(sector.size());
    for (auto& z : state) {
        double re, im;
        if (!(std::cin >> re >> im)) throw std::invalid_argument("invalid state");
        z = {re,im};
    }
    auto run = [&](const auto& h) {
        return qrd::evolve(h,std::move(state),time,dimension,tolerance,cap);
    };
    auto result = matrix_free ? run(qrd::MatrixFree(sector,model))
                              : run(qrd::Hamiltonian(sector,model));
    std::cout << std::setprecision(17) << result.steps << ' ' << result.splits << ' '
              << result.matvecs << ' ' << result.estimated_error << '\n';
    for (auto z : result.state) std::cout << z.real() << ' ' << z.imag() << '\n';
} catch (const std::exception& e) {
    std::cerr << "NUMERICAL_FAIL: " << e.what() << '\n';
    return 1;
}
