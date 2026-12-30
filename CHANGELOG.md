# Changelog

## v0.0.9-dev

### Added
- Added native PoliteScript `.polite` addons alongside Python `.py` addons.
- Native addons execute in the same runtime context before the main program, exposing their public functions and top-level values.
- Added rollback of runtime-context changes when a native addon fails to load.
- Added mixed-format addon loading and regression tests.

### Notes
- Python addons execute in the host process and are not sandboxed. Addons must explicitly declare the supported addon API version.
- Native PoliteScript addons use the interpreter's runtime permissions and execution limits.

