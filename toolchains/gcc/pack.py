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

"""Create stable CAS inputs from the pinned GCC distribution."""

import gzip
from pathlib import Path
import sys
import tarfile


def normalize(entry):
    entry.mtime = 0
    entry.uid = entry.gid = 0
    entry.uname = entry.gname = ""
    return entry


def main():
    destination, root, *paths = sys.argv[1:]
    root = Path(root)
    with open(destination, "wb") as output:
        with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as data, tarfile.open(
            fileobj=data, mode="w|", format=tarfile.GNU_FORMAT
        ) as archive:
            for path in paths:
                archive.add(root / path, arcname=path, filter=normalize)


if __name__ == "__main__":
    main()
