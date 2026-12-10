// SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// SPDX-License-Identifier: MIT
//

#include "commandLine.h"
#include "sysUtils.h"
#include "usdUtils.h"

// The headers generated for the schema, in resources/Schemas/exampleSchema
#include "exampleSchema/sensorAPI.h"
#include "exampleSchema/sensorRig.h"
#include "exampleSchema/tokens.h"

#include <usdex/core/Diagnostics.h>
#include <usdex/core/NameAlgo.h>
#include <usdex/core/StageAlgo.h>

#include <pxr/base/tf/token.h>
#include <pxr/usd/sdf/path.h>
#include <pxr/usd/usd/primRange.h>
#include <pxr/usd/usd/schemaRegistry.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/cube.h>

#include <iostream>

// Construct a sensor rig with a cube for each sensor, using the classes generated for the schema
pxr::ExampleSensorRig createSensorRig(pxr::UsdStageRefPtr stage)
{
    pxr::UsdPrim world = stage->GetDefaultPrim();

    pxr::TfToken rigName = usdex::core::getValidChildName(world, "binarylessSensorRig");
    pxr::ExampleSensorRig rig = pxr::ExampleSensorRig::Define(stage, world.GetPath().AppendChild(rigName));
    samples::setTransform(rig.GetPrim(), pxr::GfVec3d(-3, -4.5, 0));

    // The camera's kind & range are the schema fallbacks, so they remain unauthored
    pxr::UsdGeomCube cameraCube = samples::createCube(rig.GetPrim(), "camera", 0.2, pxr::GfVec3d(0.3, 0, 0.5));
    pxr::ExampleSensorAPI camera = pxr::ExampleSensorAPI::Apply(cameraCube.GetPrim());

    pxr::UsdGeomCube lidarCube = samples::createCube(rig.GetPrim(), "lidar", 0.2, pxr::GfVec3d(0, 0, 0.8));
    pxr::ExampleSensorAPI lidar = pxr::ExampleSensorAPI::Apply(lidarCube.GetPrim());
    // VtValue's constructors are explicit
    lidar.CreateKindAttr(pxr::VtValue(pxr::ExampleTokens->lidar));
    lidar.CreateRangeAttr(pxr::VtValue(100.0f));

    pxr::UsdGeomCube radarCube = samples::createCube(rig.GetPrim(), "radar", 0.2, pxr::GfVec3d(-0.3, 0, 0.5));
    pxr::ExampleSensorAPI radar = pxr::ExampleSensorAPI::Apply(radarCube.GetPrim());
    radar.CreateKindAttr(pxr::VtValue(pxr::ExampleTokens->radar));
    radar.CreateRangeAttr(pxr::VtValue(50.0f));

    rig.CreateSensorsRel().SetTargets({ camera.GetPath(), lidar.GetPath(), radar.GetPath() });
    return rig;
}

int main(int argc, char* argv[])
{
    samples::Args args = samples::parseCommonOptions(
        argc,
        argv,
        "useBinarylessSchema",
        "Authors prims with the classes of a binaryless schema using OpenUSD Exchange"
    );

    usdex::core::activateDiagnosticsDelegate();

    // Register the schema before opening or creating any stage that uses it
    samples::registerSampleSchemas();
    if (!pxr::UsdSchemaRegistry::GetInstance().FindConcretePrimDefinition(pxr::ExampleTokens->ExampleSensorRig))
    {
        std::cout << "Error registering the " << pxr::ExampleTokens->ExampleSensorRig << " schema, exiting" << std::endl;
        return -1;
    }

    std::cout << "Stage path: " << args.stagePath << std::endl;

    pxr::UsdStageRefPtr stage = samples::openOrCreateStage(args.stagePath, "World", args.fileFormatArgs);
    if (!stage)
    {
        std::cout << "Error opening or creating stage, exiting" << std::endl;
        return -1;
    }

    pxr::ExampleSensorRig rig = createSensorRig(stage);
    std::cout << "Created sensor rig: " << rig.GetPath() << std::endl;

    // Unauthored properties return the schema fallbacks
    for (const pxr::UsdPrim& prim : pxr::UsdPrimRange(rig.GetPrim()))
    {
        if (prim.HasAPI<pxr::ExampleSensorAPI>())
        {
            pxr::ExampleSensorAPI sensor(prim);
            pxr::TfToken kind;
            float range = 0.0f;
            sensor.GetKindAttr().Get(&kind);
            sensor.GetRangeAttr().Get(&range);
            std::cout << prim.GetPath() << " " << kind << " " << range << std::endl;
        }
    }

    // Save the stage to disk
    if (!samples::saveStage(stage, "OpenUSD Exchange Samples", args.usdzPath))
    {
        return -1;
    }

    return 0;
}
