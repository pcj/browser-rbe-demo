#include <iostream>

#include "absl/time/time.h"

int main() {
  const auto start = absl::FromUnixSeconds(0);
  const auto finish = start + absl::Seconds(42);
  std::cout << absl::FormatTime(finish, absl::UTCTimeZone()) << '\n';
}
