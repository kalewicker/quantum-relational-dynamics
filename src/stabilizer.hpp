#pragma once
#include "hamiltonian.hpp"
#include <numeric>

namespace qrd {

// The ordered edge slots match Sector. Each permutation fixes the specific
// labeled preparation, hence its orbit contains just that one basis state.
struct Stabilizer {
    std::vector<Mask> block, representative, sizes;
    std::size_t order = 0;

    Stabilizer(const Sector& sector, int n, Mask root) : block(sector.size(),sector.size()) {
        if (n<4 || n>6 || sector.size()!=choose(n*(n-1)/2,n))
            throw std::invalid_argument("development stabilizer sector");
        std::vector<int> p(n);
        std::iota(p.begin(),p.end(),0);
        auto slot = [n](int i,int j) {
            if (i>j) std::swap(i,j);
            return Mask{1}<<(i*(2*n-1-i)/2+j-i-1);
        };
        auto move = [](Mask mask,const auto& image) {
            Mask result=0;
            for(;mask;mask&=mask-1) result|=image[std::countr_zero(mask)];
            return result;
        };
        std::vector<std::vector<Mask>> group;
        const Mask start=sector.unrank(root);
        do {
            std::vector<Mask> image;
            for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
                image.push_back(slot(p[i],p[j]));
            if(move(start,image)==start) group.push_back(std::move(image));
        } while(std::next_permutation(p.begin(),p.end()));
        order=group.size();
        for(Mask i=0;i<sector.size();i++) {
            if(block[i]!=sector.size()) continue;
            Mask id=representative.size(), mask=sector.unrank(i);
            representative.push_back(i);
            sizes.push_back(0);
            for(const auto& image:group) {
                auto j=sector.rank(move(mask,image));
                if(block[j]==sector.size()) {
                    block[j]=id;
                    sizes.back()++;
                } else if(block[j]!=id) throw std::runtime_error("overlapping orbits");
            }
            if(!sizes.back() || order%sizes.back()) throw std::runtime_error("invalid orbit");
        }
        if(sizes.at(block.at(root))!=1) throw std::runtime_error("non-singleton start");
    }
};

class Reduced {
    using Entry = Hamiltonian::Entry;
    std::vector<Entry> entries;
    std::vector<std::size_t> offsets{0};
public:
    double intertwining=0, hermitian=0;

    Reduced(const Hamiltonian& h,const Stabilizer& s) {
        // P[i,a]=1/sqrt(size[a]) for i in a. Build B from one row per
        // block, including the diagonal and all intra-block transitions.
        for(auto i:s.representative) {
            std::map<Mask,Complex> sums;
            for(auto [j,z]:h.row(i)) sums[s.block[j]]+=z;
            for(auto [b,z]:sums) if(z!=Complex{})
                entries.push_back({b,z*std::sqrt(double(s.sizes[s.block[i]])/s.sizes[b])});
            offsets.push_back(entries.size());
        }
        // Check every entry of HP-PB, including entries absent from B.
        for(Mask i=0;i<h.size();++i) {
            std::map<Mask,Complex> diff;
            for(auto [j,z]:h.row(i))
                diff[s.block[j]]+=z/std::sqrt(double(s.sizes[s.block[j]]));
            auto a=s.block[i];
            for(auto [b,z]:row(a)) diff[b]-=z/std::sqrt(double(s.sizes[a]));
            for(auto [b,z]:diff) {
                if(!(std::abs(z)<=1e-12)) throw std::runtime_error("intertwining failure");
                intertwining=std::max(intertwining,std::abs(z));
            }
        }
        for(Mask i=0;i<size();++i) for(auto [j,z]:row(i)) {
            auto other=row(j);
            auto it=std::lower_bound(other.begin(),other.end(),i,
                [](const auto& e,Mask k){return e.column<k;});
            if(it==other.end() || it->column!=i) throw std::runtime_error("missing transpose");
            double error=std::abs(z-std::conj(it->value));
            if(!(error<=1e-12)) throw std::runtime_error("non-Hermitian reduction");
            hermitian=std::max(hermitian,error);
        }
    }
    std::size_t size() const {return offsets.size()-1;}
    std::span<const Entry> row(std::size_t i) const {
        return std::span<const Entry>(entries).subspan(offsets[i],offsets[i+1]-offsets[i]);
    }
    std::vector<Complex> apply(std::span<const Complex> x) const {
        if(x.size()!=size()) throw std::invalid_argument("reduced dimension");
        std::vector<Complex> y(size());
        for(std::size_t i=0;i<size();i++) for(auto [j,z]:row(i)) y[i]+=z*x[j];
        return y;
    }
};
}
