#!/bin/bash

set -e

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
source "${SCRIPT_DIR}/configure_python_package_index.sh"
SOURCE_DIR="${SCRIPT_DIR}/../../source"
export PYTHONPATH="${SOURCE_DIR}/python:${SOURCE_DIR}/tests${PYTHONPATH:+:${PYTHONPATH}}"
# The tests validate stages that use the sample schemas, which must be registered before the test process composes any stage
SCHEMAS_DIR=$( cd -- "${SCRIPT_DIR}/../../resources/Schemas" &> /dev/null && pwd )
export PXR_PLUGINPATH_NAME="${SCHEMAS_DIR}/*/${PXR_PLUGINPATH_NAME:+:${PXR_PLUGINPATH_NAME}}"

# Check for --reuse argument and rebuild args without it
REUSE_VENV=0
ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        --reuse)
            REUSE_VENV=1
            shift
            ;;
        *)
            ARGS+=("$1")
            shift
            ;;
    esac
done

echo "Running script in ${SCRIPT_DIR}/../.."
pushd "${SCRIPT_DIR}/../.." > /dev/null

# No usd-exchange wheels are published for macOS, so use the active python3. It must import the SDK & OpenUSD modules
# (e.g. via PYTHONPATH) and usd_validation_nvidia (e.g. a venv with usd-validation-nvidia installed).
if [[ "$(uname -s)" == "Darwin" ]]; then
    if ! python3 -c "import usdex.core, usd_validation_nvidia" > /dev/null 2>&1; then
        echo "On macOS, python3 must import usdex, pxr & usd_validation_nvidia: install usd-validation-nvidia and add" >&2
        echo "the python modules of your OpenUSD Exchange SDK and OpenUSD builds to PYTHONPATH" >&2
        exit 1
    fi
    python3 -m unittest discover -v -s source/tests "${ARGS[@]}"
    popd > /dev/null
    exit 0
fi

# Setup the build environment
VENV=./_build/tests/venv
# The schema-dev extra's requirements are installed outside the venv, so that the samples run without them, as applications that use a schema do
SCHEMA_DEV=./_build/tests/schema-dev
export USDEX_SAMPLES_SCHEMA_DEV_PATH="$(pwd)/_build/tests/schema-dev"

if [[ ${REUSE_VENV} -eq 1 ]]; then
    if [[ -d "${VENV}" ]]; then
        echo "Reusing existing venv: ${VENV}"
    else
        echo "No existing venv found, creating new one: ${VENV}"
        REUSE_VENV=0
    fi
fi

if [[ ${REUSE_VENV} -eq 0 ]]; then
    echo "Building: ${VENV}"
    if [[ -d "${VENV}" ]]; then
        rm -rf "${VENV}"
    fi

    "${SCRIPT_DIR}/../packman/python.sh" -m venv "${VENV}"
    source "${VENV}/bin/activate"

    # Get the usd-exchange version from packman XML
    USDEX_VERSION=$("${SCRIPT_DIR}/../packman/python.sh" "${SCRIPT_DIR}/get_usdex_version.py")

    # Install packages with optional private index
    echo "Installing usd-exchange wheel version ${USDEX_VERSION} from ${PIP_EXTRA_INDEX_URL}"
    python3 -m pip install "usd-exchange[test]==${USDEX_VERSION}"

    rm -rf "${SCHEMA_DEV}"
    mapfile -t SCHEMA_DEV_REQUIREMENTS < <(python3 "${SCRIPT_DIR}/get_schema_dev_requirements.py")
    if [[ ${#SCHEMA_DEV_REQUIREMENTS[@]} -gt 0 ]]; then
        echo "Installing the schema-dev requirements to ${SCHEMA_DEV}: ${SCHEMA_DEV_REQUIREMENTS[*]}"
        python3 -m pip install --target "${SCHEMA_DEV}" "${SCHEMA_DEV_REQUIREMENTS[@]}"
    fi
else
    source "${VENV}/bin/activate"
fi

# Run the tests with the filtered arguments
python3 -m unittest discover -v -s source/tests "${ARGS[@]}"

popd > /dev/null
