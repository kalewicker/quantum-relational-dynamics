#include "krylov.hpp"
#include <iostream>
#include <numbers>

struct Diamond {
    double sign;
    std::size_t size() const { return 4; }
    qrd::State apply(const qrd::State& x) const {
        return {x[1]+x[2], x[0]+x[3], x[0]+sign*x[3], x[1]+sign*x[2]};
    }
};

int main() {
    for (double sign : {-1., 1.}) {
        for (double t : {.1, .4, 1., std::numbers::pi/2}) {
            auto y = qrd::evolve(Diamond{sign}, {1.,0.,0.,0.}, t);
            const double expected = sign < 0 ? 0 : -std::pow(std::sin(t),2);
            if (std::abs(y.state[3]-expected) > 1e-12) {
                std::cerr << "diamond amplitude mismatch at t=" << t << " sign=" << sign << '\n';
                return 1;
            }
        }
    }
}
