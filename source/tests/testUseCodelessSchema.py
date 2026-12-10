# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

import importlib.util
import os
import pathlib
import shutil
import subprocess
import sysconfig
import tempfile

import utils.BaseTestCase as BaseTestCaseModule
import utils.fileFormat
import utils.shell
from pxr import Usd, UsdGeom
from utils.ScopedEnvVar import ScopedEnvVar

SCHEMA_DIR = pathlib.Path(__file__).resolve().parent.parent.parent / "resources" / "Schemas" / "exampleSchema"

# tools/wheel/test.* install the requirements of usd-exchange's schema-dev extra here, outside the test venv
SCHEMA_DEV_PATH = os.environ.get("USDEX_SAMPLES_SCHEMA_DEV_PATH")


class UseCodelessSchemaTestCase(BaseTestCaseModule.BaseTestCase):

    sampleName = "useCodelessSchema"

    def _checkStageContents(self, stagePath, textFlag):
        self.runAssetValidator(stagePath)

        stage = Usd.Stage.Open(stagePath)
        self.assertTrue(stage)

        defaultPrim = stage.GetDefaultPrim()
        self.assertTrue(defaultPrim)
        self.assertEqual("World", defaultPrim.GetName())

        rig = defaultPrim.GetChild("sensorRig")
        self.assertEqual(rig.GetTypeName(), "ExampleSensorRig")
        self.assertTrue(rig.IsA(UsdGeom.Xformable))

        # the name, kind, range, and whether those values are authored rather than the schema fallbacks
        sensors = [
            ("camera", "camera", 10.0, False),
            ("lidar", "lidar", 100.0, True),
            ("radar", "radar", 50.0, True),
        ]
        self.assertEqual(rig.GetRelationship("example:rig:sensors").GetTargets(), [rig.GetPath().AppendChild(sensor[0]) for sensor in sensors])
        for name, kind, sensorRange, authored in sensors:
            prim = rig.GetChild(name)
            self.assertTrue(prim.IsA(UsdGeom.Cube), name)
            self.assertTrue(prim.HasAPI("ExampleSensorAPI"), name)
            kindAttr = prim.GetAttribute("example:sensor:kind")
            rangeAttr = prim.GetAttribute("example:sensor:range")
            self.assertEqual(kindAttr.Get(), kind)
            self.assertEqual(rangeAttr.Get(), sensorRange)
            self.assertEqual(kindAttr.HasAuthoredValue(), authored, name)
            self.assertEqual(rangeAttr.HasAuthoredValue(), authored, name)

        stage = None

    def runSampleOptions(self, script, programPath):
        with tempfile.TemporaryDirectory() as tempDirStr:
            tempDir = pathlib.Path(tempDirStr)
            argsRuns = [
                (pathlib.Path(tempDir / "test_stage.usdc").as_posix(), None),
                (pathlib.Path(tempDir / "test_stage.usda").as_posix(), None),
                (pathlib.Path(tempDir / "test_stage_binary.usd").as_posix(), None),
                (pathlib.Path(tempDir / "test_stage_text.usd").as_posix(), "--usda"),
            ]

            for args in argsRuns:
                if args[1]:
                    return_code, output = utils.shell.run_shell_script(script, programPath, "-p", args[0], args[1])
                else:
                    return_code, output = utils.shell.run_shell_script(script, programPath, "-p", args[0])
                self.assertEqual(return_code, 0, output)
                self._checkStageContents(args[0], args[1])
                utils.fileFormat.checkLayerFormat(self, args[0], args[1])

            # The sample registers the schema itself, without the test environment's plugin path
            with ScopedEnvVar("PXR_PLUGINPATH_NAME", "", ["Windows", "Linux"]):
                stagePath = pathlib.Path(tempDir / "test_stage_registered.usda").as_posix()
                return_code, output = utils.shell.run_shell_script(script, programPath, "-p", stagePath)
            self.assertEqual(return_code, 0, output)
            self._checkStageContents(stagePath, None)

            # Test invalid options
            return_code, output = utils.shell.run_shell_script(script, programPath, "-p", pathlib.Path(tempDir / "test_stage.usdc").as_posix(), "-a")
            self.assertEqual(return_code, 2)

    def testSamplesRunWithoutJinja2(self):
        # Applications that use a codeless schema don't need the schema development tools, so neither do the samples
        self.assertIsNone(importlib.util.find_spec("jinja2"))

    def testSchemaIsCurrent(self):
        # The plugin files must be regenerated with usdexGenSchema whenever the schema.usda changes
        usdexGenSchema = shutil.which("usdexGenSchema", path=sysconfig.get_path("scripts"))
        self.assertTrue(usdexGenSchema, "the usd-exchange wheel did not install usdexGenSchema")
        result = subprocess.run(
            [
                usdexGenSchema,
                "--validate",
                str(SCHEMA_DIR / "schema.usda"),
                str(SCHEMA_DIR),
            ],
            capture_output=True,
            text=True,
            env=dict(os.environ, PYTHONPATH=os.pathsep.join(filter(None, [SCHEMA_DEV_PATH, os.environ.get("PYTHONPATH")]))),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
