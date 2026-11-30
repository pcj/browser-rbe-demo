# Bazel remote execution in browser tabs

A small testbed for developing and benchmarking Bazel remote execution with
Linux ARM64 workers running inside Chromium tabs. The same Bazel targets are
available for local and native ARM64 controls. Dependency versions and the
Bazel release are pinned in the workspace.

## Workloads

| Target | What runs |
| --- | --- |
| `//:smoke` | A Linux architecture probe and one C++ compile and link using Abseil headers |
| `//workloads/shell:fanout` | 64 independent short actions for queueing, staging, and slot-count measurements |
| `//workloads/cpp:time_demo` | An ordinary C++ binary linking Abseil's time and time-zone libraries |
| `//workloads/go:report` | Pure Go compile and link with the pinned rules_go SDK |
| `//workloads/java:report` | Java 21 library compilation with the standard Java toolchain |
| `//workloads/proto:report` | Protobuf descriptor generation with a well-known-type import and prebuilt `protoc` |
| `//workloads/rust:report` | Rust library compilation with the pinned rules_rust toolchain |
| `//:mixed` | All five languages plus the architecture probe |

## Run locally

Use Bazelisk or Bazel 8.9.0. A local C++ compiler is needed for the local
control. Python 3 is needed to prepare the downloadable C++ toolchain for
the ARM64 lanes and to run the benchmark script.

```sh
bazel build //:mixed
cat bazel-bin/workloads/shell/execution-platform.txt
```

## Run in browser tabs

1. Create or choose a Linux ARM64 browser pool in your scheduler. Open its join
   link in each participating tab and wait for the workers to come online.
2. Copy the settings template privately and edit the endpoint, cache, instance
   name, and optional client credentials to match the pool.

   ```sh
   install -m 600 .bazelrc.local.example .bazelrc.local
   ```

3. Start with the small workloads on the stock browser worker. The portable
   config uses the bundled BusyBox shell and supplies its own C++ compiler.

   ```sh
   bazel build --config=browser-rbe --config=portable-guest --config=benchmark \
     --remote_download_outputs=all //:smoke //workloads/proto:report
   cat bazel-bin/workloads/shell/execution-platform.txt
   ```

4. Use a browser guest with a Linux ARM64 glibc userspace and Bash for the
   full mixed graph. The reference environment is Ubuntu 24.04 ARM64
   with GCC and G++ 13 and binutils in the guest image. Java and Rust use
   the SDKs supplied by their Bazel toolchains. The Rust inputs exceed a
   128 MiB admission limit. A development worker with 768 MiB of guest RAM
   and a 1.5 GiB declared-input cap is the reference setup. A cold Go SDK
   bootstrap can take several minutes. For uncached mixed trials, use a
   scheduler action timeout of 30 minutes. The worker needs
   [directory output support](https://github.com/bazel-contrib/bcr-frontend/pull/590)
   for the Go standard library.

   ```sh
   bazel build --config=browser-rbe --config=benchmark //:mixed
   ```

The browser config selects `OSFamily=Linux`, `Arch=arm64`, and
`workerRuntime=browser` and disables local action fallback. The probe output
should be `Linux aarch64`. Use the invocation ID in the scheduler to confirm
which browser workers ran the actions. The native ARM64 config uses the
same Ubuntu GCC toolchain as the full browser lane. It expects its own
native-pool endpoint or instance in `.bazelrc.local`. Use the same guest
userspace and compiler versions for comparisons, and a new cache instance
when changing the system toolchain.

The [BCR browser worker’s development server](https://github.com/bazel-contrib/bcr-frontend/blob/main/tools/browser-execution-worker/serve.mjs)
can serve a guest disk from `BCR_BROWSER_GUEST_IMAGE`. Set the guest
RAM in the development worker if your deployed worker has a fixed lower
limit. In the reference test, the stock 256 MiB guest ran out of Java heap
while building the JDK classpath. The small smoke and Protobuf targets also
run against the stock BusyBox worker with `--config=portable-guest`.

The local build has been checked with all five languages. In a loopback
scheduler test with stock Chromium browser workers, the portable smoke and
Protobuf build executed six remote actions. The browser-built descriptor
matched the local descriptor byte for byte. The benchmark script also
ran all 64 fanout actions remotely in four tabs.

The full mixed graph passed on the Ubuntu ARM64 browser pool in a resumed
validation run that reused completed actions. The Go builder and standard
library still ran in Chromium, taking about 7 and 16 minutes respectively.
The resulting Go executable ran in a clean browser guest. The Java JAR
and Protobuf descriptor matched their local counterparts byte for byte. The full mixed target also
passed in eight Chromium tabs on the Ubuntu reference setup, reusing
verified cache entries from the preceding validation runs. The Go builder,
standard library, report compilation, and link all ran in browser workers.

## Benchmark

```sh
python3 benchmarks/run.py --config browser-rbe --portable-guest \
  --label warm-tabs --jobs 8 --runs 3 //workloads/shell:fanout
python3 benchmarks/run.py --config native-arm64-rbe \
  --label native-arm64 --jobs 8 --runs 3 //workloads/shell:fanout
```

Every trial gets a fresh Bazel output base and invocation ID. The script keeps
a profile, compact execution log, and JSON timing record under the ignored
`benchmark-results/` directory. It removes the temporary output base after
the trial. Use a regular build with `--remote_download_outputs=all` to keep
artifacts for comparison.

Remote trials bypass the remote **action cache** by default, so the actions
execute again. The shared CAS and any browser-side input cache can still be
warm. Keep the same workers for warm trials and use fresh browser profiles
for cold trials. Record the worker revision, browser version, guest image,
number of online slots, and cache state alongside the measurements. Use
the same targets and job count when comparing execution lanes.

The portable C++ toolchain uses the pinned
[bazel-contrib musl toolchain release](https://github.com/bazel-contrib/musl-toolchain/releases/tag/v0.2.0).
Its Bazel packaging is adapted from the browser toolchain experiment in
Abseil. The other workloads use the standard Bzlmod language rules.
