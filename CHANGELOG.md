# Changelog

## v0.1.0-dev

### Added
- Added native PoliteScript `.polite` addons alongside Python `.py` addons.
- Native addons execute in the same runtime context before the main program and expose public functions and top-level values.
- Added rollback of runtime-context changes and output when native addon execution fails.
- Added mixed-format addon loading, cross-format duplicate-name checks, a native example, and regression tests.
- Refreshed the documentation website with an addon guide and interactive native-addon example.

### Cleanup
- Restored the complete historical changelog and refreshed the README with current setup, permissions, addon, and development instructions.

### Notes
- Python addons execute in the host process and are not sandboxed. Native addons use PoliteScript runtime permissions and execution limits.


## v0.0.9-dev

### Added
- Added native PoliteScript `.polite` addons alongside Python `.py` addons.
- Native addons execute in the same runtime context before the main program, exposing their public functions and top-level values.
- Added rollback of runtime-context changes when a native addon fails to load.
- Added mixed-format addon loading and regression tests.

### Notes
- Python addons execute in the host process and are not sandboxed. Addons must explicitly declare the supported addon API version.
- Native PoliteScript addons use the interpreter's runtime permissions and execution limits.

