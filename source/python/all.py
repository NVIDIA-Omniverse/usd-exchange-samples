# SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

import pathlib
import subprocess
import sys

import common.sysUtils


def main():
    # each sample writes UTF-8, which is echoed here, so this must write it too
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    samples = common.sysUtils.getAllSamples()
    for sample in samples:
        print(f"=== Running {sample} === ")
        cmdline = [sys.executable]
        samplePath = pathlib.Path(__file__).parent / f"{sample}.py"
        cmdline.append(samplePath.as_posix())
        if len(sys.argv) > 1:
            cmdline.extend(sys.argv[1:])

        completed = subprocess.run(cmdline, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        if completed.returncode != 0:
            print(f"Error running sample {sample}: {completed.stdout}")
            return completed.returncode
        else:
            print(completed.stdout)
    print("=== All samples completed ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
