# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

"""Print the requirements of the installed usd-exchange wheel's schema-dev extra, one per line"""

import importlib.metadata


def main():
    for requirement in importlib.metadata.requires("usd-exchange") or []:
        spec, _, marker = requirement.partition(";")
        # e.g. `jinja2<4,>=3.1.6; extra == "schema-dev"`, whose marker quotes & spacing vary
        if marker.replace(" ", "").replace("'", "").replace('"', "") in ("extra==schema-dev", "extra==schema_dev"):
            print(spec.strip())


if __name__ == "__main__":
    main()
