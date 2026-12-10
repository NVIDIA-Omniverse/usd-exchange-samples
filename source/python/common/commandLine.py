# SPDX-FileCopyrightText: Copyright (c) 2024-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

import os
import pathlib
import sys

import common.sysUtils


def parseCommonOptions(parser):
    # Prim & display names can be any Unicode, which Windows can't encode in its ANSI code page when stdout is redirected
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    stagePath = common.sysUtils.getDefaultStagePath(".usdc")

    parser.add_argument("-a", "--usda", action="store_true", help="Output a text stage rather than binary")
    parser.add_argument("-p", "--path", action="store", default=stagePath, help="Alternate destination stage path")
    parser.add_argument("-z", "--usdz", action="store_true", help="Package the output stage as USDZ")
    args = parser.parse_args()
    args.fileFormatArgs = dict()
    args.usdzPath = None

    # Stage path and format:
    # --path c:\folder\stage.usdc --usda -> error about invalid arg combo
    # --path c:\folder\stage.usda --usda -> redundant but silent pass
    # --path c:\folder\stage.usd --usda -> use file format args to steer the layer format

    if args.usda and stagePath == args.path:
        args.path = common.sysUtils.getDefaultStagePath(".usda")
    else:
        pathExtension = str(pathlib.Path(args.path).suffix).casefold()
        if args.usda and ".usdc" == pathExtension:
            print("Error parsing arguments: Inconsistent use of --usda with a .usdc stage")
            parser.print_help()
            sys.exit(2)
        elif args.usda and ".usd" == pathExtension:
            # Usd.UsdFileFormat.Tokens.FormatArg doesn't exist, but it should
            # Usd.UsdaFileFormat.Tokens.Id doesn't exist, but it should
            args.fileFormatArgs = {"format": "usda"}

    if args.usdz:
        # Author with absolute layer identifiers so packaging preserves component payload paths.
        args.path = pathlib.Path(os.path.abspath(args.path)).as_posix()
        args.usdzPath = pathlib.Path(args.path).with_suffix(".usdz").as_posix()

    return args
