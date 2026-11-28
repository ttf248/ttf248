#include <algorithm>
#include <iostream>
#include <string>
#include <tuple>
#include <vector>

struct Photo {
    std::string id;
    std::string utc;
};

int main(int argc, char** argv) {
    const bool time_only = argc == 2 && std::string(argv[1]) == "--time-only";
    std::vector<Photo> photos;
    for (Photo p; std::cin >> p.id >> p.utc;) {
        photos.push_back(p);
    }

    // UTC values arrive with identical precision and a Z suffix.
    if (time_only) {
        std::stable_sort(photos.begin(), photos.end(), [](const Photo& a, const Photo& b) {
            return a.utc < b.utc;
        });
    } else {
        std::sort(photos.begin(), photos.end(), [](const Photo& a, const Photo& b) {
            return std::tie(a.utc, a.id) < std::tie(b.utc, b.id);
        });
    }
    for (const auto& p : photos) {
        std::cout << p.id << '\n';
    }
}
