# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

import argparse
import sys

import common.commandLine
import common.sysUtils
import common.usdUtils
import usdex.core
from pxr import Gf, Usd

# Register the schema before using its generated Python package, which registering also makes importable
common.sysUtils.registerSampleSchemas()
import example  # isort: skip


# Construct a sensor rig with a cube for each sensor, using the classes generated for the schema
def createSensorRig(stage):
    world = stage.GetDefaultPrim()

    rigName = usdex.core.getValidChildName(world, "binarylessSensorRig")
    rig = example.SensorRig.Define(stage, world.GetPath().AppendChild(rigName))
    common.usdUtils.setTransform(rig.GetPrim(), position=Gf.Vec3d(-3, -4.5, 0))

    # The camera's kind & range are the schema fallbacks, so they remain unauthored
    camera = example.SensorAPI.Apply(common.usdUtils.createCube(rig.GetPrim(), "camera", size=0.2, position=Gf.Vec3d(0.3, 0, 0.5)).GetPrim())

    lidar = example.SensorAPI.Apply(common.usdUtils.createCube(rig.GetPrim(), "lidar", size=0.2, position=Gf.Vec3d(0, 0, 0.8)).GetPrim())
    lidar.CreateKindAttr(example.Tokens.lidar)
    lidar.CreateRangeAttr(100.0)

    radar = example.SensorAPI.Apply(common.usdUtils.createCube(rig.GetPrim(), "radar", size=0.2, position=Gf.Vec3d(-0.3, 0, 0.5)).GetPrim())
    radar.CreateKindAttr(example.Tokens.radar)
    radar.CreateRangeAttr(50.0)

    rig.CreateSensorsRel().SetTargets([camera.GetPath(), lidar.GetPath(), radar.GetPath()])
    return rig


def main(args):
    # The schema was registered on import, before any stage that uses it is opened or created
    if not Usd.SchemaRegistry().FindConcretePrimDefinition(example.Tokens.ExampleSensorRig):
        print(f"Error registering the {example.Tokens.ExampleSensorRig} schema, exiting")
        sys.exit(-1)

    print(f"Stage path: {args.path}")

    stage = common.usdUtils.openOrCreateStage(identifier=args.path, fileFormatArgs=args.fileFormatArgs)
    if not stage:
        print("Error opening or creating stage, exiting")
        sys.exit(-1)

    rig = createSensorRig(stage)
    print(f"Created sensor rig: {rig.GetPath()}")

    # Unauthored properties return the schema fallbacks. OpenUSD's functions that take a schema type
    # can't take a generated Python class, so pass them the schema's name instead
    for prim in Usd.PrimRange(rig.GetPrim()):
        if prim.HasAPI(example.Tokens.ExampleSensorAPI):
            sensor = example.SensorAPI(prim)
            print(f"{prim.GetPath()} {sensor.GetKindAttr().Get()} {sensor.GetRangeAttr().Get():g}")

    # Save the stage to disk
    if not common.usdUtils.saveStage(stage, "OpenUSD Exchange Samples", args.usdzPath):
        sys.exit(-1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Authors prims with the classes of a binaryless schema using OpenUSD Exchange",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    main(common.commandLine.parseCommonOptions(parser))
