#!/bin/sh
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
set -eu

root=${0%/*}
mkdir -p "$root/sdk"
for archive in "$root/compiler.tar.gz" "$root/linker.tar.gz"; do
    if [ -f "$archive" ]; then
        tar -xzf "$archive" -C "$root/sdk"
    fi
done
exec "$root/sdk/bin/aarch64-linux-musl-gcc" "$@"
