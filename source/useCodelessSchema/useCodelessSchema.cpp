// SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// SPDX-License-Identifier: MIT
//

#include "commandLine.h"
#include "sysUtils.h"
#include "usdUtils.h"

#include <usdex/core/AttributeAlgo.h>
#include <usdex/core/Diagnostics.h>
#include <usdex/core/NameAlgo.h>
#include <usdex/core/StageAlgo.h>

#include <pxr/base/tf/token.h>
#include <pxr/usd/sdf/path.h>
#include <pxr/usd/usd/primRange.h>
#include <pxr/usd/usd/relationship.h>
#include <pxr/usd/usd/schemaRegistry.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/cube.h>

#include <iostream>

// The names the schema declares, in resources/Schemas/exampleSchema/schema.usda
// clang-format off
PXR_NAMESPACE_USING_DIRECTIVE
TF_DEFINE_PRIVATE_TOKENS(
    exampleTokens,
    (ExampleSensorRig)
    (ExampleSensorAPI)
    ((sensorKind, "example:sensor:kind"))
    ((sensorRange, "example:sensor:range"))
    ((rigSensors, "example:rig:sensors"))
    (lidar)
    (radar)
);
// clang-format on

// Construct a sensor rig with a cube for each sensor
pxr::UsdPrim createSensorRig(pxr::UsdStageRefPtr stage)
{
    pxr::UsdPrim world = stage->GetDefaultPrim();

    // The rig is a prim of the schema's ExampleSensorRig type. Typed schemas have no SDK helper, so define the prim with the type's name
    pxr::TfToken rigName = usdex::core::getValidChildName(world, "sensorRig");
    pxr::UsdPrim rig = stage->DefinePrim(world.GetPath().AppendChild(rigName), exampleTokens->ExampleSensorRig);
    samples::setTransform(rig, pxr::GfVec3d(-3, -3, 0));

    // The camera's kind & range are the schema fallbacks, so they remain unauthored
    pxr::UsdPrim camera = samples::createCube(rig, "camera", 0.2, pxr::GfVec3d(0.3, 0, 0.5)).GetPrim();
    camera.ApplyAPI(exampleTokens->ExampleSensorAPI);

    pxr::UsdPrim lidar = samples::createCube(rig, "lidar", 0.2, pxr::GfVec3d(0, 0, 0.8)).GetPrim();
    lidar.ApplyAPI(exampleTokens->ExampleSensorAPI);
    // VtValue's constructors are explicit
    usdex::core::setEffectiveAttributeValue(lidar, exampleTokens->sensorKind, pxr::VtValue(exampleTokens->lidar));
    usdex::core::setEffectiveAttributeValue(lidar, exampleTokens->sensorRange, pxr::VtValue(100.0f));

    pxr::UsdPrim radar = samples::createCube(rig, "radar", 0.2, pxr::GfVec3d(-0.3, 0, 0.5)).GetPrim();
    radar.ApplyAPI(exampleTokens->ExampleSensorAPI);
    usdex::core::setEffectiveAttributeValue(radar, exampleTokens->sensorKind, pxr::VtValue(exampleTokens->radar));
    usdex::core::setEffectiveAttributeValue(radar, exampleTokens->sensorRange, pxr::VtValue(50.0f));

    rig.GetRelationship(exampleTokens->rigSensors).SetTargets({ camera.GetPath(), lidar.GetPath(), radar.GetPath() });
    return rig;
}

int main(int argc, char* argv[])
{
    samples::Args args = samples::parseCommonOptions(argc, argv, "useCodelessSchema", "Authors prims with a codeless schema using OpenUSD Exchange");

    usdex::core::activateDiagnosticsDelegate();

    // Register the schema before opening or creating any stage that uses it
    samples::registerSampleSchemas();
    if (!pxr::UsdSchemaRegistry::GetInstance().FindConcretePrimDefinition(exampleTokens->ExampleSensorRig))
    {
        std::cout << "Error registering the " << exampleTokens->ExampleSensorRig << " schema, exiting" << std::endl;
        return -1;
    }

    std::cout << "Stage path: " << args.stagePath << std::endl;

    pxr::UsdStageRefPtr stage = samples::openOrCreateStage(args.stagePath, "World", args.fileFormatArgs);
    if (!stage)
    {
        std::cout << "Error opening or creating stage, exiting" << std::endl;
        return -1;
    }

    pxr::UsdPrim rig = createSensorRig(stage);
    std::cout << "Created sensor rig: " << rig.GetPath() << std::endl;

    // Unauthored properties return the schema fallbacks
    for (const pxr::UsdPrim& prim : pxr::UsdPrimRange(rig))
    {
        if (prim.HasAPI(exampleTokens->ExampleSensorAPI))
        {
            pxr::TfToken kind;
            float range = 0.0f;
            prim.GetAttribute(exampleTokens->sensorKind).Get(&kind);
            prim.GetAttribute(exampleTokens->sensorRange).Get(&range);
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
