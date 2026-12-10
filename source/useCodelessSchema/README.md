# OpenUSD Exchange Samples: useCodelessSchema

This sample demonstrates how to register a codeless schema and author prims with it. [Schemas](https://openusd.org/release/api/_usd__page__generating_schemas.html) define prim types and API schemas, with their properties and fallback values. A codeless schema needs no compiled library: OpenUSD reads it from a `plugInfo.json` and a `generatedSchema.usda`, which work with any compatible OpenUSD runtime.

The schema is in [resources/Schemas/exampleSchema](../../resources/Schemas/exampleSchema). It defines an `ExampleSensorAPI` API schema, which describes a sensor mounted on a prim, and an `ExampleSensorRig` typed schema, an `Xform` that groups sensors. The schema is also binaryless, so its directory has the Python package and C++ headers that [useBinarylessSchema](../useBinarylessSchema/README.md) uses, which this sample doesn't need. See [Developing Schemas](https://docs.omniverse.nvidia.com/usd/code-docs/usd-exchange-sdk/latest/docs/schema-development.html) for a full walkthrough of creating a codeless schema.

## Generating the schema

The `plugInfo.json` and `generatedSchema.usda` are generated from the `schema.usda` by `usdexGenSchema`, which wraps and extends OpenUSD's `usdGenSchema` as bundled with the OpenUSD Exchange SDK. For codeless schemas, it also fills the `plugInfo.json` placeholders, so the plugin works from the directory it is generated in. Install it with the `schema-dev` extra of the `usd-exchange` wheel, then regenerate the files whenever the `schema.usda` changes:

```bash
pip install usd-exchange[schema-dev]
usdexGenSchema resources/Schemas/exampleSchema/schema.usda resources/Schemas/exampleSchema
```

A plugin can be generated into any directory, such as a build directory. The samples keep the generated files in the repository instead, so that they run without the schema development tools. The sample tests check that the files are current, using the `schema-dev` extra's Jinja2 from outside their test environment, so that the samples themselves run without it, like any application that uses a codeless schema:

```bash
usdexGenSchema --validate resources/Schemas/exampleSchema/schema.usda resources/Schemas/exampleSchema
```

## Registering the schema

OpenUSD must register a schema's plugin before any stage that uses it is opened or created. The samples register every plugin in `resources/Schemas` with `PlugRegistry::RegisterPlugins()`, see `registerSampleSchemas()` in [sysUtils.h](../common/include/sysUtils.h) and [sysUtils.py](../python/common/sysUtils.py). Alternatively, list the plugin directories in the `PXR_PLUGINPATH_NAME` environment variable before the process starts.

Register the plugins before anything in the process uses the OpenUSD schema registry, which is a singleton that reads the registered plugins once. Anything that calls `UsdSchemaRegistry::GetInstance()` (`Usd.SchemaRegistry()` in Python) initializes it, including opening, creating, or validating a stage, and other code can do so very early in a process. A plugin registered after that still reports successful `Plug` registration, but its schemas are not available. This is why the sample tests list the plugins in `PXR_PLUGINPATH_NAME`, as the test process uses the schema registry before it runs each sample.

## USD Modules
The Gf, Plug, Sdf, Tf, Usd, UsdGeom modules are used.

## OpenUSD Exchange SDK functions

- createStage()
- getValidChildName()
- defineCube()
- setLocalTransform()
- setEffectiveAttributeValue()
- saveStage()

## Languages

This sample is implemented in both C++ and Python.  To run:

- `[./]run.[bat, sh] useCodelessSchema`
- `python[3] source/python/useCodelessSchema.py`

## Hardcoded items

- If a stage is created, it will have a default prim named "World", Z-up axis, 1 m linear units
- An `ExampleSensorRig` prim is created at location (-3, -3, 0) with three Cube prims underneath that represent its sensors
- `ExampleSensorAPI` is applied to each sensor, and the rig's `example:rig:sensors` relationship targets them
  - /World/sensorRig/camera: a camera with a range of 10, which are the schema fallbacks, so neither value is authored
  - /World/sensorRig/lidar: a lidar with a range of 100
  - /World/sensorRig/radar: a radar with a range of 50

## Command Line Arguments

```
Usage:
  useCodelessSchema [OPTION...]

  -a, --usda      Output a text stage rather than binary
  -h, --help      Print usage
  -p, --path arg  Alternate destination stage path
  -z, --usdz      Package the output stage as USDZ
```
