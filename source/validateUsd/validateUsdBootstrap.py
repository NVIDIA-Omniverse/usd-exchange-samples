# SPDX-FileCopyrightText: Copyright (c) 2022-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: MIT
#

import dataclasses
import os
import re
import sys

import common.sysUtils
import usd_validation_nvidia
from pxr import Ar, Sdr
from usd_validation_nvidia import ValidationArgsExec, create_validation_parser

_MDL_SDR_COMPLIANCE_MESSAGE = re.compile(r"sourceType 'mdl' specified on shader prim .* not found in sdrRegistry\.")


def _isMdlSdrComplianceIssue(issue):
    if "mdl" in Sdr.Registry().GetAllShaderNodeSourceTypes():
        return False
    return bool(_MDL_SDR_COMPLIANCE_MESSAGE.fullmatch(issue.message))


mdlSdrComplianceIssuePredicate = usd_validation_nvidia.IssuePredicates.And(
    usd_validation_nvidia.IssuePredicates.IsRule(usd_validation_nvidia.UsdShadeShaderSdrCompliance),
    _isMdlSdrComplianceIssue,
)


class SamplesValidationEngine(usd_validation_nvidia.ValidationEngine):

    # the engine's predicate filters the results, so the MDL issues count towards neither the report nor the exit status
    @property
    def predicate(self):
        return usd_validation_nvidia.IssuePredicates.And(
            super().predicate,
            usd_validation_nvidia.IssuePredicates.Not(mdlSdrComplianceIssuePredicate),
        )


class SamplesValidationArgsExec(ValidationArgsExec):

    def _create_engine(self):
        engine = super()._create_engine()
        return SamplesValidationEngine(**{field.name: getattr(engine, field.name) for field in dataclasses.fields(engine) if field.init})


def getCoreMaterialsPath():
    scriptToCoreMaterialsPath = "../../_build/target-deps/omni_core_materials/Base"
    scriptdir = os.path.dirname(os.path.realpath(__file__))
    absCoreMatPath = os.path.abspath(os.path.join(scriptdir, scriptToCoreMaterialsPath))
    return absCoreMatPath


def main():
    # Register the sample schemas, so that stages using them validate
    common.sysUtils.registerSampleSchemas()

    # Define the search path that allows "OmniPBR.mdl" and "OmniGlass.mdl" to resolve
    searchPaths = [getCoreMaterialsPath()]

    # Create a default resolver context with the search paths
    resolverContext = Ar.DefaultResolverContext(searchPaths)

    # Bind the resolver context to make it the current context
    with Ar.ResolverContextBinder(resolverContext):
        parser = create_validation_parser()
        args = SamplesValidationArgsExec(parser.parse_args())
        if not args.run_validation():
            sys.exit(1)


if __name__ == "__main__":
    main()
