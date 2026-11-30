#include <iostream>

#include "absl/base/config.h"

int main() {
  std::cout << "C++ probe (Abseil LTS " << ABSL_LTS_RELEASE_VERSION << ")\n";
}
