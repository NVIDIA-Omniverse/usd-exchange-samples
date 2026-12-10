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


# Construct a sensor rig with a cube for each sensor
def createSensorRig(stage):
    world = stage.GetDefaultPrim()

    # The rig is a prim of the schema's ExampleSensorRig type. Typed schemas have no SDK helper, so define the prim with the type's name
    rigName = usdex.core.getValidChildName(world, "sensorRig")
    rig = stage.DefinePrim(world.GetPath().AppendChild(rigName), "ExampleSensorRig")
    common.usdUtils.setTransform(rig, position=Gf.Vec3d(-3, -3, 0))

    # The camera's kind & range are the schema fallbacks, so they remain unauthored
    camera = common.usdUtils.createCube(rig, "camera", size=0.2, position=Gf.Vec3d(0.3, 0, 0.5)).GetPrim()
    camera.ApplyAPI("ExampleSensorAPI")

    lidar = common.usdUtils.createCube(rig, "lidar", size=0.2, position=Gf.Vec3d(0, 0, 0.8)).GetPrim()
    lidar.ApplyAPI("ExampleSensorAPI")
    usdex.core.setEffectiveAttributeValue(lidar, "example:sensor:kind", "lidar")
    usdex.core.setEffectiveAttributeValue(lidar, "example:sensor:range", 100.0)

    radar = common.usdUtils.createCube(rig, "radar", size=0.2, position=Gf.Vec3d(-0.3, 0, 0.5)).GetPrim()
    radar.ApplyAPI("ExampleSensorAPI")
    usdex.core.setEffectiveAttributeValue(radar, "example:sensor:kind", "radar")
    usdex.core.setEffectiveAttributeValue(radar, "example:sensor:range", 50.0)

    rig.GetRelationship("example:rig:sensors").SetTargets([camera.GetPath(), lidar.GetPath(), radar.GetPath()])
    return rig


def main(args):
    # Register the schema before opening or creating any stage that uses it
    common.sysUtils.registerSampleSchemas()
    if not Usd.SchemaRegistry().FindConcretePrimDefinition("ExampleSensorRig"):
        print("Error registering the ExampleSensorRig schema, exiting")
        sys.exit(-1)

    print(f"Stage path: {args.path}")

    stage = common.usdUtils.openOrCreateStage(identifier=args.path, fileFormatArgs=args.fileFormatArgs)
    if not stage:
        print("Error opening or creating stage, exiting")
        sys.exit(-1)

    rig = createSensorRig(stage)
    print(f"Created sensor rig: {rig.GetPath()}")

    # Unauthored properties return the schema fallbacks
    for prim in Usd.PrimRange(rig):
        if prim.HasAPI("ExampleSensorAPI"):
            kind = prim.GetAttribute("example:sensor:kind").Get()
            sensorRange = prim.GetAttribute("example:sensor:range").Get()
            print(f"{prim.GetPath()} {kind} {sensorRange:g}")

    # Save the stage to disk
    if not common.usdUtils.saveStage(stage, "OpenUSD Exchange Samples", args.usdzPath):
        sys.exit(-1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Authors prims with a codeless schema using OpenUSD Exchange",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    main(common.commandLine.parseCommonOptions(parser))
