# Copyright 2026 The Abseil Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

load("@rules_cc//cc/private/toolchain:unix_cc_toolchain_config.bzl", "cc_toolchain_config")
load("@rules_cc//cc/toolchains:cc_toolchain.bzl", "cc_toolchain")

_BIN = "upstream/bin/aarch64-linux-musl-"

_SDK = "%crosstool_top%/sdk/"

filegroup(
    name = "compiler",
    srcs = [
        "compiler.tar.gz",
        "gcc.sh",
    ],
)

filegroup(
    name = "linker",
    srcs = [
        "gcc.sh",
        "linker.tar.gz",
    ],
)

filegroup(
    name = "all_files",
    srcs = [
        ":compiler",
        ":linker",
        _BIN + "ar",
        _BIN + "cpp",
        _BIN + "gcov",
        _BIN + "nm",
        _BIN + "objcopy",
        _BIN + "objdump",
        _BIN + "strip",
    ],
)

filegroup(name = "empty")

cc_toolchain_config(
    name = "config",
    abi_libc_version = "musl",
    abi_version = "aarch64",
    compiler = "gcc",
    cpu = "aarch64",
    cxx_builtin_include_directories = [
        _SDK + "aarch64-linux-musl/include",
        _SDK + "lib/gcc/aarch64-linux-musl/11.3.0/include",
        _SDK + "lib/gcc/aarch64-linux-musl/11.3.0/include-fixed",
    ],
    host_system_name = "aarch64-linux-musl",
    link_flags = ["-no-canonical-prefixes"],
    link_libs = [
        "-lstdc++",
        "-lm",
    ],
    target_libc = "musl",
    target_system_name = "aarch64-linux-musl",
    tool_paths = {
        "ar": _BIN + "ar",
        "cpp": _BIN + "cpp",
        "gcov": _BIN + "gcov",
        "gcc": "gcc.sh",
        "ld": "gcc.sh",
        "nm": _BIN + "nm",
        "objcopy": _BIN + "objcopy",
        "objdump": _BIN + "objdump",
        "strip": _BIN + "strip",
    },
    toolchain_identifier = "browser-arm64-gcc",
    unfiltered_compile_flags = [
        "-fno-canonical-system-headers",
        "-no-canonical-prefixes",
    ],
)

cc_toolchain(
    name = "cc",
    all_files = ":all_files",
    ar_files = _BIN + "ar",
    as_files = ":compiler",
    compiler_files = ":compiler",
    dwp_files = ":empty",
    linker_files = ":linker",
    objcopy_files = _BIN + "objcopy",
    strip_files = _BIN + "strip",
    supports_param_files = True,
    toolchain_config = ":config",
    toolchain_identifier = "browser-arm64-gcc",
)

toolchain(
    name = "linux_arm64",
    exec_compatible_with = [
        "@platforms//cpu:aarch64",
        "@platforms//os:linux",
    ],
    target_compatible_with = [
        "@platforms//cpu:aarch64",
        "@platforms//os:linux",
    ],
    toolchain = ":cc",
    toolchain_type = "@bazel_tools//tools/cpp:toolchain_type",
    visibility = ["//visibility:public"],
)
