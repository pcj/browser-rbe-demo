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

"""Prepares the ARM64 GCC inputs for the browser workers."""

_TARGET = "aarch64-linux-musl"
_GCC_LIB = "lib/gcc/" + _TARGET + "/11.3.0"
_GCC_LIBEXEC = "libexec/gcc/" + _TARGET + "/11.3.0"
_DRIVER = "bin/" + _TARGET + "-gcc"

def _pack(ctx, python, name, files):
    result = ctx.execute([
        python,
        "-I",
        ctx.path(ctx.attr._packer),
        ctx.path(name),
        ctx.path("upstream"),
    ] + files)
    if result.return_code:
        fail("Could not prepare %s: %s" % (name, result.stderr))

def _browser_gcc_repository_impl(ctx):
    ctx.download_and_extract(
        url = "https://github.com/bazel-contrib/musl-toolchain/releases/download/v0.2.0/musl-1.2.3-platform-aarch64-unknown-linux-gnu-target-aarch64-linux-musl.tar.gz",
        output = "upstream",
        sha256 = "8d213f077497bd1f4102c478b114261b90215f42cf507bc0ad897be2f93a93d1",
    )
    ctx.delete("upstream/BUILD.bazel")

    python = ctx.which("python3")
    if python == None:
        fail("Preparing the browser GCC toolchain requires Python 3 on the Bazel client")

    _pack(ctx, python, "compiler.tar.gz", [
        _DRIVER,
        _TARGET + "/bin/as",
        _TARGET + "/include",
        _GCC_LIB + "/include",
        _GCC_LIB + "/include-fixed",
        _GCC_LIBEXEC + "/cc1",
        _GCC_LIBEXEC + "/cc1plus",
    ])
    _pack(ctx, python, "linker.tar.gz", [
        _DRIVER,
        _TARGET + "/bin/ld",
        _TARGET + "/lib",
        _GCC_LIB,
        _GCC_LIBEXEC + "/collect2",
    ])
    ctx.template("BUILD.bazel", ctx.attr._build, executable = False)
    ctx.template("gcc.sh", ctx.attr._launcher, executable = True)

browser_gcc_repository = repository_rule(
    implementation = _browser_gcc_repository_impl,
    attrs = {
        "_build": attr.label(default = Label("//toolchains/gcc:sdk.BUILD")),
        "_launcher": attr.label(default = Label("//toolchains/gcc:gcc.sh")),
        "_packer": attr.label(default = Label("//toolchains/gcc:pack.py")),
    },
)
