# OpenUSD Exchange Samples: useBinarylessSchema

This sample demonstrates how to author prims with the classes of a binaryless schema. A binaryless schema is a [codeless schema](../useCodelessSchema/README.md) for which `usdexGenSchema` also generates a codeful API: a Python package and inline C++ headers, which have the same classes and methods as a codeful build of the schema, without any compiled library. See [Binaryless Schemas](https://docs.omniverse.nvidia.com/usd/code-docs/usd-exchange-sdk/latest/docs/schema-development.html#binaryless-schemas) for how to generate and use one.

Binaryless schemas are experimental in OpenUSD Exchange SDK 3.1. Their generated API, the customData that configures them, and the layout of their generated files may change in future releases.

The schema is the one [useCodelessSchema](../useCodelessSchema/README.md) uses, in [resources/Schemas/exampleSchema](../../resources/Schemas/exampleSchema). It defines an `ExampleSensorAPI` API schema, which describes a sensor mounted on a prim, and an `ExampleSensorRig` typed schema, an `Xform` that groups sensors.

## Generating the schema

The schema's `GLOBAL` prim sets `usdexGenerateBinarylessAPI` beside `skipCodeGeneration`, and its classes and properties set `className` and `apiName`, so that its C++ classes are named `ExampleSensorAPI` and `ExampleSensorRig`, with methods such as `GetRangeAttr()`. It also sets `usdexLicenseHeader`, which `usdexGenSchema` writes at the top of each generated file.

Next to the `plugInfo.json` and `generatedSchema.usda`, `usdexGenSchema` generates `sensorAPI.h`, `sensorRig.h`, and `tokens.h`, and the `example` Python package. Regenerate them all whenever the `schema.usda` changes, as described in [useCodelessSchema](../useCodelessSchema/README.md#generating-the-schema):

```bash
usdexGenSchema resources/Schemas/exampleSchema/schema.usda resources/Schemas/exampleSchema
```

## Using the schema

The schema's plugin must still be registered before any stage that uses it is opened or created, as for any codeless schema. See [Registering the schema](../useCodelessSchema/README.md#registering-the-schema). Neither the Python package nor the headers register it themselves.

- **Python**: `registerSampleSchemas()` also adds each plugin directory to `sys.path`, so the sample registers the schemas and then imports the `example` package. Its classes can't be passed to OpenUSD functions that take a schema type, such as `Usd.Prim.HasAPI()`, so the sample passes the schema's name, `example.Tokens.ExampleSensorAPI`, instead.
- **C++**: the build adds `resources/Schemas` to the include paths, and the sample includes the headers by the plugin directory's name, e.g. `exampleSchema/sensorAPI.h`. The headers are inline, so the sample links only the OpenUSD libraries it already uses.

## USD Modules
The Gf, Plug, Sdf, Tf, Usd, UsdGeom modules are used.

## OpenUSD Exchange SDK functions

- createStage()
- getValidChildName()
- defineCube()
- setLocalTransform()
- saveStage()

## Example Schema functions

The classes and methods that `usdexGenSchema` generates for the schema, which the sample uses:

| C++ | Python |
| --- | --- |
| `ExampleSensorRig::Define()` | `example.SensorRig.Define()` |
| `ExampleSensorRig::CreateSensorsRel()` | `example.SensorRig.CreateSensorsRel()` |
| `ExampleSensorAPI::Apply()` | `example.SensorAPI.Apply()` |
| `ExampleSensorAPI::CreateKindAttr()` | `example.SensorAPI.CreateKindAttr()` |
| `ExampleSensorAPI::CreateRangeAttr()` | `example.SensorAPI.CreateRangeAttr()` |
| `ExampleSensorAPI::GetKindAttr()` | `example.SensorAPI.GetKindAttr()` |
| `ExampleSensorAPI::GetRangeAttr()` | `example.SensorAPI.GetRangeAttr()` |
| `ExampleTokens` | `example.Tokens` |

## Languages

This sample is implemented in both C++ and Python.  To run:

- `[./]run.[bat, sh] useBinarylessSchema`
- `python[3] source/python/useBinarylessSchema.py`

## Hardcoded items

- If a stage is created, it will have a default prim named "World", Z-up axis, 1 m linear units
- An `ExampleSensorRig` prim is created at location (-3, -4.5, 0) with three Cube prims underneath that represent its sensors
- `ExampleSensorAPI` is applied to each sensor, and the rig's `example:rig:sensors` relationship targets them
  - /World/binarylessSensorRig/camera: a camera with a range of 10, which are the schema fallbacks, so neither value is authored
  - /World/binarylessSensorRig/lidar: a lidar with a range of 100
  - /World/binarylessSensorRig/radar: a radar with a range of 50

## Command Line Arguments

```
Usage:
  useBinarylessSchema [OPTION...]

  -a, --usda      Output a text stage rather than binary
  -h, --help      Print usage
  -p, --path arg  Alternate destination stage path
  -z, --usdz      Package the output stage as USDZ
```
