#!/bin/bash

set -e

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
source "${SCRIPT_DIR}/tools/wheel/configure_python_package_index.sh"
# No usd-exchange wheels are published for macOS, so use the active python3. It must import the SDK & OpenUSD modules
# (e.g. via PYTHONPATH) and usd_validation_nvidia (e.g. a venv with usd-validation-nvidia installed).
if [[ "$(uname -s)" == "Darwin" ]]; then
    export PYTHONPATH="${SCRIPT_DIR}/source/python${PYTHONPATH:+:${PYTHONPATH}}"
    if ! python3 -c "import usdex.core, usd_validation_nvidia" > /dev/null 2>&1; then
        echo "On macOS, python3 must import usdex, pxr & usd_validation_nvidia: install usd-validation-nvidia and add" >&2
        echo "the python modules of your OpenUSD Exchange SDK and OpenUSD builds to PYTHONPATH" >&2
        exit 1
    fi
    python3 "${SCRIPT_DIR}/source/validateUsd/validateUsdBootstrap.py" "$@"
    exit 0
fi

export PYTHONPATH="${SCRIPT_DIR}/source/python"
export PACKMAN_PYTHON="${SCRIPT_DIR}/tools/packman/python.sh"
export VENV="${SCRIPT_DIR}/_build/usdex_env"

if [[ -d "${VENV}" ]]; then
    echo "Using existing venv: ${VENV}"
    source "${VENV}/bin/activate"
else
    echo "Building venv: ${VENV}"
    "${PACKMAN_PYTHON}" -m venv "${VENV}"

    # Get the usd-exchange version from packman XML
    USDEX_VERSION=$("${PACKMAN_PYTHON}" "${SCRIPT_DIR}/tools/wheel/get_usdex_version.py")

    source "${VENV}/bin/activate"

    # Install packages with optional private index
    echo "Installing usd-exchange wheel version ${USDEX_VERSION} from ${PIP_EXTRA_INDEX_URL}"
    python3 -m pip install "usd-exchange[test]==${USDEX_VERSION}"
fi

python3 "${SCRIPT_DIR}/source/validateUsd/validateUsdBootstrap.py" "$@"
