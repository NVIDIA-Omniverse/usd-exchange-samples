@echo off
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
call "%SCRIPT_DIR%configure_python_package_index.bat"
set "SOURCE_DIR=%SCRIPT_DIR%..\..\source"
set "PYTHONPATH=%SOURCE_DIR%\python;%SOURCE_DIR%\tests;%PYTHONPATH%"
REM The tests validate stages that use the sample schemas, which must be registered before the test process composes any stage
for %%i in ("%SCRIPT_DIR%..\..\resources\Schemas") do set "SCHEMAS_DIR=%%~fi"
set "PXR_PLUGINPATH_NAME=%SCHEMAS_DIR%\*\;%PXR_PLUGINPATH_NAME%"

REM Check for --reuse argument and rebuild args without it
set "REUSE_VENV=0"
set "ARGS="
:parse_args
if "%1"=="--reuse" (
    set REUSE_VENV=1
    shift
    goto :parse_args
)
if "%1"=="" goto :done_parsing
set ARGS=!ARGS! %1
shift
goto :parse_args
:done_parsing

echo Running script in "%SCRIPT_DIR%..\.."
pushd "%SCRIPT_DIR%..\.." > nul

REM Setup the build environment
set "VENV=.\_build\tests\venv"
REM The schema-dev extra's requirements are installed outside the venv, so that the samples run without them, as applications that use a schema do
set "SCHEMA_DEV=.\_build\tests\schema-dev"
set "USDEX_SAMPLES_SCHEMA_DEV_PATH=%CD%\_build\tests\schema-dev"

if %REUSE_VENV%==1 (
    if exist "%VENV%" (
        echo Reusing existing venv: %VENV%
        goto :activate_venv
    ) else (
        echo No existing venv found, creating new one: %VENV%
    )
)

echo Building: %VENV%
if exist "%VENV%" (
    rd /s /q "%VENV%"
)

call "%SCRIPT_DIR%..\packman\python.bat" -m venv "%VENV%"
if %errorlevel% neq 0 ( exit /b %errorlevel% )

:activate_venv
call "%VENV%\Scripts\activate.bat"
if %errorlevel% neq 0 ( exit /b %errorlevel% )

if %REUSE_VENV%==0 (
    REM Get the usd-exchange version from packman XML
    for /f "delims=" %%i in ('call "%SCRIPT_DIR%..\packman\python.bat" "%SCRIPT_DIR%get_usdex_version.py"') do set "USDEX_VERSION=%%i"

    REM Install packages with optional private index
    echo Installing usd-exchange wheel version !USDEX_VERSION! from !PIP_EXTRA_INDEX_URL!
    python.exe -m pip install usd-exchange[test]==!USDEX_VERSION!
    if !errorlevel! neq 0 ( exit /b !errorlevel! )

    if exist "%SCHEMA_DEV%" (
        rd /s /q "%SCHEMA_DEV%"
    )
    set "SCHEMA_DEV_REQUIREMENTS="
    for /f "delims=" %%r in ('python.exe "%SCRIPT_DIR%get_schema_dev_requirements.py"') do set SCHEMA_DEV_REQUIREMENTS=!SCHEMA_DEV_REQUIREMENTS! "%%r"
    if defined SCHEMA_DEV_REQUIREMENTS (
        echo Installing the schema-dev requirements to %SCHEMA_DEV%:!SCHEMA_DEV_REQUIREMENTS!
        python.exe -m pip install --target "%SCHEMA_DEV%" !SCHEMA_DEV_REQUIREMENTS!
        if !errorlevel! neq 0 ( exit /b !errorlevel! )
    )
)

REM Run the tests with the filtered arguments
python.exe -m unittest discover -v -s source\tests !ARGS!
if !errorlevel! neq 0 ( exit /b !errorlevel! )

endlocal
