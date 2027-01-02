# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [5.0.13-b0] - 2027-01-02
### Changed
- **Logging**: Stopping or updating the app no longer logs a restart warning. The warning now only appears when the app exits unexpectedly.

## [5.0.12] - 2027-01-02
### Changed
- **Supervisor**: The app now calls the Supervisor API over its own Unix socket when available. Older Supervisors still use TCP with the token. The debug log shows which one is used.
- **Dependencies**: Dependency updates (pydantic v2.14.4, pyyaml v6.0.5, Home Assistant base images).
- **Repository**: All text files, including the AppArmor profile, now use LF line endings, enforced by `.gitattributes`. The profile's content is unchanged.

### Fixed
- **MQTT**: Diagnostic entity names no longer repeat the device name ("S0PCM Reader S0PCM Reader Status"). Existing entity IDs stay the same.

## [5.0.11] - 2026-11-15
### Changed
- **Code Quality**: App options and the Supervisor MQTT service are now read into typed models, so every option is type-checked. An `options.json` that fails validation now logs an error and starts with default settings.
- **Code Quality**: Meter publishing and state recovery are now fully type-checked, with MQTT discovery configs validated by a typed model.

### Fixed
- **MQTT**: A custom MQTT host no longer picks up the Mosquitto App's credentials from Supervisor discovery. Leave the host empty to use auto-discovery.
- **Logging**: Supervisor MQTT discovery failures are now logged as warnings with their cause, instead of silently falling back to `127.0.0.1`.

## [5.0.10] - 2026-11-06
### Changed
- **Python**: Upgraded the runtime to Python 3.15.
- **Dependencies**: Dependency updates (pydantic v2.14.2, Home Assistant base images).
- **Shutdown**: Termination signals now stop the app through Python 3.15's `TaskGroup.cancel()`, cancelling only the app's own tasks.
- **Code Quality**: The code is now strictly type-checked with mypy, and Home Assistant and Supervisor API responses are validated with typed models.

## [5.0.9] - 2026-11-01
### Changed
- **Dependencies**: Dependency updates (serialx v1.15.1, Home Assistant base images).

## [5.0.8] - 2026-10-18
### Changed
- **Dependencies**: Dependency updates (serialx v1.14.0, pydantic v2.14.1, Home Assistant base images).

### Fixed
- **Startup**: Replaced deprecated `bashio::addon.*` calls with `bashio::app.*` to silence deprecation warnings in the startup banner.

## [5.0.7] - 2026-10-03
### Changed
- **Dependencies**: Dependency updates (serialx v1.11.0).

## [5.0.6] - 2026-09-09
### Changed
- **Dependencies**: Dependency updates (serialx v1.10.0, pydantic v2.13.5).

## [5.0.5] - 2026-08-29
### Changed
- **Serial Connection**: Switched to native `serialx.async_list_serial_ports` for non-blocking serial port auto-detection and enumeration.
- **Dependencies**: Dependency updates (serialx v1.9.0).

## [5.0.4] - 2026-07-29
### Changed
- **Dependencies**: Maintenance updates for Docker base image digests, Python packages, and GitHub Actions workflows.

## [5.0.3] - 2026-06-25
### Added
- **CI/CD**: Integrated `zizmor` static analysis linter to audit GitHub Actions workflows for security vulnerabilities and best practices locally and on push/pull requests.

### Changed
- **CI/CD**: Hardened all GitHub Actions workflows against template injection, credential persistence, and excessive secret access.
- **Dependencies**: Dependency updates.

### Fixed
- **Serial Connection**: Fixed an issue where only the first pulse counter (counter 1) reset/rolled over at 00:00. Now, all pulse counters correctly reset to 0 and roll over to yesterday's counts when the day changes (closes #327).

## [5.0.2] - 2026-06-20
### Fixed
- **CI/CD**: Pinned all base image digests in `build.yaml` and the `Dockerfile` to satisfy OpenSSF Scorecard `Pinned-Dependencies` requirements and automated digest updates in Renovate configuration.

## [5.0.1] - 2026-06-20
### Added
- **Memory Optimization**: Integrated `jemalloc` as a custom memory allocator in the Home Assistant addon container to reduce memory fragmentation and footprint over long runtimes.

### Changed
- **Dependencies**: Bumped Home Assistant base images to `3.14-alpine3.24` (Alpine 3.24) in `build.yaml`.

## [5.0.0] - 2026-06-16
### Added
- **Asyncio Architecture**: Complete rewrite of the application core to run on a single-threaded `asyncio` event loop. Replaced `paho-mqtt` with `aiomqtt` and ported the serial read loop to use non-blocking `serialx.AsyncSerial`. This eliminates background threads and locking primitives (`threading.Lock`), resolving potential race conditions and improving system resource utilization. This transition dramatically reduces CPU overhead and memory footprint, making internal state updates **~90x more efficient** in benchmarks.
- **USB Port Auto-Detection**: Enumerate and automatically select S0PCM serial ports (CH340 chipset/Vendor ID `0x1a86`) when no device path is manually specified, falling back to any USB serial or standard interface. Made the `device` configuration parameter optional in the Home Assistant configuration schema to allow leaving it empty for auto-detection.
- **Improved Reconnection & Error State Syncing**: Added resilient MQTT reconnection logic using `asyncio.TaskGroup`. The connection error state is now safely retained upon connection failure and published to the MQTT broker immediately upon successful reconnection, prior to clearing it via a delayed timer.

### Fixed
- **USB Auto-Detection Schema**: Removed `device: null` default option to prevent voluptuous schema validation errors when saving configuration with an unselected serial port.
- **Add-on Hardware Access**: Added `uart: true` permission flag to container configuration to allow scanning and mapping host USB serial interfaces inside the container.

### Security
- **Integer Overflow Guard**: Added 32-bit signed integer clamping to meter `total` and `today` accumulators, preventing corrupt serial data from exceeding the HA number entity maximum (2,147,483,647).
- **MQTT Topic Sanitization**: Strengthened meter name sanitization by filtering non-printable characters (control chars, null bytes) in both MQTT command handling and discovery topic construction, preventing log injection and topic corruption.
- **Healthcheck Hardening**: Tightened Docker HEALTHCHECK process detection to require both a Python interpreter and the script name in the cmdline, preventing false positives from non-Python processes.

### Changed
- **Serial Timeout**: Changed default serial read timeout from infinite (`None`) to 30 seconds, ensuring the serial thread can detect hardware hangs and respond to shutdown signals.
- **CI/CD**: Fixed `git config --global` scope in the `sync-to-beta-repo` CI job to use local repository scope for consistency and OpenSSF best practices.
- **Dependencies**: Replaced `paho-mqtt` dependency with `aiomqtt` and updated other dependencies (including `serialx` to 1.8.2).

## [4.3.4] - 2026-06-13
### Changed
- **Dependencies**: Dependency updates (serialx v1.8.1).

## [4.3.3] - 2026-05-14
### Changed
- **Dependencies**: Dependency updates (serialx v1.8.0).

## [4.3.2] - 2026-05-11
### Changed
- **Dependencies**: Dependency updates.

### Security
- **SAST**: Resolved security scanning (SAST) warnings to ensure codebase integrity and security.

## [4.3.1] - 2026-05-10
### Changed
- **Dependencies**: Dependency updates.
- **Code Quality**: Added strict return type annotations to internal MQTT and Serial handler methods for improved reliability.
- **Home Assistant Integration**: Transitioned the Startup Time diagnostic sensor to use the new `uptime` device class and `mdi:clock-start` icon. The add-on now dynamically detects your Home Assistant Core version via the Supervisor API and automatically falls back to the legacy `timestamp` class if you are running a version older than 2025.5.0!

### Security
- **Credentials**: Implemented Pydantic `SecretStr` for MQTT credentials to ensure automatic redaction in logs.

## [4.3.0] - 2026-05-02
### Changed
- **Dependencies**: Migrated serial communication library from `pyserial` (unmaintained) to `serialx`, the modern successor with native async support, used by the Home Assistant ecosystem.
- **Serial Connection**: Updated `serialx` usage to use its native context manager for safer resource cleanup, enabled exclusive mode to prevent port conflicts, and added automatic logging of available serial ports on connection failure to aid in debugging.
### Fixed
- **Documentation**: Fixed a broken Troubleshooting link in `README.md`, corrected a legacy config key reference in `DOCS.md`, and updated `CONTRIBUTING.md` and `tests/README.md` to show Linux/bash commands as the primary option.

## [4.2.4] - 2026-04-16
### Added
- **Quality Assurance**: Integrated a new `lint` command into `./tests/docker-test.sh` for easy Docker-based code formatting and linting using Ruff.

### Changed
- **Dependencies**: Upgraded to **Python 3.14-alpine** for all App and Standalone images, ensures compatibility with the latest Python features.
- **Dependencies**: Updated `uv` base images to the latest version and regenerated `uv.lock`.
- **Security**: Updated GitHub CodeQL analysis to the latest major version (v3).
- **MQTT**: Enabled **message retention** for the App `status` topic. This ensures Home Assistant and other clients always see the current availability state immediately upon connection, even if the App started first.

### Fixed
- **Testing**: Resolved a race condition in the integration test suite that caused intermittent timeouts during broker restarts.
- **Testing**: Fixed a legacy Python 2 syntax error in the integration test `verifier.py` script.

### Workflow
- **Automation**: Added a `release.sh` script to automate the entire release process (dev → beta → main), including branch syncing, CI monitoring, and PR management.

## [4.2.3] - 2026-04-12
### Fixed
- **MQTT**: Fixed an issue where meter discovery payloads lacked the required `"name"` property on the linked device info schema, silencing a Home Assistant core warning.

### Changed
- **Dependencies**: Dependency updates

## [4.2.2] - 2026-04-11
### Changed
- **CI/CD**: Converted the Publish workflow from a `workflow_run` trigger to a reusable workflow (`workflow_call`), ensuring workflow changes on `beta` are tested with the correct version instead of always using `main`'s copy.
- **CI/CD**: Switched all publish pipeline decisions (release type, image tags, version bumping) from branch-based logic to version-based logic, enabling stable releases to be published directly from the `beta` branch.
- **Security**: Applied explicit least-privilege permissions to all test workflow jobs instead of relying on a top-level default.


## [4.2.1] - 2026-03-30

### Added
- **Security**: Integrated **GitHub CodeQL** static analysis to automatically detect potential security vulnerabilities and bugs in the Python codebase.
- **Branch Protection**: Added a `.github/CODEOWNERS` file to enforce ownership-based code reviews, aligning with OpenSSF Best Practices.

### Changed
- **Security Hardening**: Performed a comprehensive audit and hardening of all GitHub Actions workflows to meet OpenSSF Scorecard requirements:
    - Implemented **SHA-pinning** for all community and official actions (including `home-assistant/builder`) to prevent supply chain attacks.
    - Enforced the **Principle of Least Privilege** by setting `permissions: read-all` at the top level and using granular job-level permissions.
    - Mitigated dangerous workflow patterns in `publish.yml` by sanitizing untrusted context variables (`github.event.workflow_run`).
- **Security Policy**: Updated `SECURITY.md` with explicit vulnerability reporting links and coordinated disclosure timelines.

### Fixed
- **Automation**: Fixed a bug in the `update_copyright.yml` workflow where the current year was not being correctly exported to the environment.

## [4.2.0] - 2026-03-28

### Added
- **Standalone Mode**: Introduced a dedicated Docker build (`Dockerfile.standalone`) and automated publishing to GHCR for running the app in non-Home Assistant environments.
- **Workflow**: Added dynamic run-naming to the `Publish` workflow to explicitly show the triggering branch (e.g., `main` or `beta`) in the GitHub Actions UI.

### Changed
- **Dependencies**: Updated various CI dependencies, including `docker/setup-qemu-action` to v4 and `astral-sh/setup-uv` to the latest version.
- **CI/CD Build System**: Migrated the main GitHub Actions publishing workflow away from the deprecated monolithic `home-assistant-builder` action to the officially recommended, modular reusable sub-actions. This resolves several long-standing maintenance issues and improves build reliability.

## [4.1.0] - 2026-03-16

### Added
- **Security**: Implemented **Cosign** signing for App images using the official Home Assistant Builder with keyless identity (Sigstore/Fulcio). This ensures a verifiable supply chain for all distributed images.
- **Workflow**: Added a new `Publish` GitHub Action to automate signed builds and publishing to GHCR.

### Changed
- **Dependencies**: Updated `ruff` to v0.15.5 and `uv` to v0.10.10 for improved development efficiency and security.
- **Infrastructure**: Updated GitHub Actions to use the latest versions (`actions/checkout@v6`, `docker/login-action@v4`) for improved security and performance.

## [4.0.1] - 2026-03-13

> [!CAUTION]
> **Upgrading from v3.x?** Version 4.0.0 introduced a complete **Configuration Overhaul**. You will need to re-enter your settings. Please review the [v4.0.0 release notes](#400---2026-03-08) for the full migration guide before upgrading.

### Added
- **Integration Testing**: Enhanced the standalone MQTT test suite (`verifier.py`) to actively assert Home Assistant discovery payloads, dynamic runtime renaming, and unhappy-path resilience against broker crashes without data loss.

### Changed
- **Performance**: Migrated all Docker dependency installation and locking workflows from `pip` to `uv`, drastically reducing image build times and making dependency updates significantly faster.
- **Build Reproducibility**: Consolidated all Python dependencies into `pyproject.toml` with a single `uv.lock` file, replacing the scattered `requirements.txt` / `requirements.lock` files. Pinned the `uv` Docker image to a specific version for deterministic builds.

### Fixed
- **Build Caching**: Re-enabled BuildKit cache mounts during `uv` dependency installation by removing the conflicting `--no-cache` flag.
- **Standalone Test Build**: Fixed `Dockerfile.test_app` installing from unpinned `requirements.txt` instead of the lock file.

## [4.0.0] - 2026-03-08
### Breaking Changes
- **Configuration Overhaul**: The Home Assistant App configuration options have been completely restructured with grouped schemas (Basic/Advanced MQTT Settings, Security & TLS Settings) to provide a better user experience. Manual configuration keys in `options.json` have changed significantly (e.g., `mqtt_host` is now nested under `mqtt: host`).
- **Terminology Update**: Systematically replaced all user-facing instances of "Add-on" with "App" across Home Assistant UI texts and project documentation.

> [!IMPORTANT]
> **Migration Guide**: Because v4.0.0 requires you to re-enter your configuration settings due to the schema overhaul, we strongly recommend installing the **S0PCM Reader (Beta)** app alongside your current **v3.2.1** stable app.
> 1. Add the beta repository: `https://github.com/darkrain-nl/home-assistant-addon-s0pcm-reader-beta`
> 2. Install S0PCM Reader (Beta) and configure it with your settings.
> 3. Stop v3.2.1, disable its **Start on Boot** toggle, and then start the Beta app.
> 4. Once you verify the Beta is reading your meter correctly, you can leave the beta running until v4.0.0 hits the stable channel. When it does, just update the Stable app, copy your new settings over, and you're good to go!

### Added
- **UI Default Visibility**: Known system defaults (e.g. `base_topic: s0pcmreader`, `tls_port: 8883`) natively render in the Home Assistant options window for better clarity without overriding Supervisor discovery logic.

### Changed
- **Shutdown Reliability**: MQTT error-clearing timer now runs as a daemon thread, preventing it from blocking clean process shutdown.
- **Code Quality**: Simplified condition in discovery module and fixed a docstring typo in the serial handler.
- **Contributing Guide**: Added `CONTRIBUTING.md` (GitHub-standard contributor guide) covering architecture, project structure, dev setup, code standards, release process, and how to submit PRs.
- **Documentation Fix**: Updated the standalone `options.json` example in `DOCS.md` to reflect the new nested configuration structure.

## [3.2.1] - 2026-03-01
### Changed
- **Code Simplification**: Removed duplicate test helper code and inlined trivial constants for a cleaner codebase.
- **Improved Type Safety**: Discovery functions now accept typed `MeterState` objects directly instead of untyped dictionaries, completing the Pydantic model migration.
- **Reduced Global Coupling**: Discovery module functions now receive the application context explicitly as a parameter instead of relying on a hidden global singleton.
- **Test Coverage**: Achieved 100.00% unified test suite coverage by resolving test pollution and covering error-handling edge cases in handlers.

## [3.2.0] - 2026-02-22
### Security
- **TLS Hardening**: TLS connections no longer silently fall back to unencrypted plaintext if the TLS handshake fails. The addon will now retry with TLS instead of downgrading.
- **MQTT Topic Sanitization**: Meter names are now sanitized to remove MQTT special characters (`/`, `+`, `#`), preventing potential topic injection.
- **Payload Size Limits**: Incoming MQTT command payloads are now limited to 256 bytes to guard against oversized messages.
- **Transitive Dependency Pinning**: All transitive Python dependencies are now fully pinned via lock files (`requirements.lock`, `requirements-test.lock`), reducing supply chain risk.

### Changed
- **Maintenance**: Restricted Renovate updates to the `dev` branch only to ensure all dependencies are vetted in development before being promoted to `main`.
- **Dependency Updates**: Updated `ruff` to version 0.15.2 across all testing environments.
- **Sensor Availability**: Meter sensors now include MQTT availability tracking. Sensors will show as "Unavailable" in Home Assistant when the addon is offline, preventing stale data on dashboards.
- **Code Quality**: Expanded linting rules with `S` (security/bandit), `SIM` (simplify), and `PTH` (pathlib enforcement) for stricter static analysis.

### Fixed
- **Sticky Error Sensor**: Fixed a bug where the `s0pcmreader/error` sensor would get stuck on "MQTT connection failed" and never clear back to "No Error" even after the addon successfully reconnected to the broker.
- **Verbose Logs**: Silenced full Python tracebacks in the logs when the MQTT broker is starting up or restarting. It now only logs the standard warning message.

## [3.1.0] - 2026-02-15
### Changed
- **Documentation Overhaul**:
  - **README.md**: Redesigned as a clean landing page with quick links.
  - **DOCS.md**: Reorganized into a comprehensive manual, including a new **Cookbook** for Home Assistant integration.
  - **Cookbook**: Added recipes for converting pulses to units (m³/kWh) and calculating flow rates (L/min) using native HA Helpers.
  - **Standalone Support**: Moved Docker/Standalone instructions to `DOCS.md` and updated them to prioritize local builds.
  
## [3.0.3] - 2026-02-14
### Added
- **Security Policy**: Added `SECURITY.md` to the repository to provide clear guidelines on reporting vulnerabilities.
- **Documentation**: Minor documentation improvements.

## [3.0.2] - 2026-02-14
### Added
- **Docker Healthcheck**: Added health monitoring for both HA addon and standalone Docker modes. Enables the HA Supervisor watchdog toggle to automatically restart the addon if it becomes unresponsive.
- **Release Automation**: Added a GitHub Actions workflow that automatically creates GitHub Releases with notes from the CHANGELOG when a version tag is pushed.

## [3.0.1] - 2026-02-13
### Changed
- **Dependency Updates**: Updated `ruff` to version 0.15.1 for improved linting and code quality checks.

## [3.0.0] - 2026-02-02
### Changed
- **Complete Architecture Redesign**: Rebuilt the entire application with a modern, modular structure for better reliability and maintainability. The previous 1500-line monolithic script has been reorganized into focused, specialized components.
- **Improved Startup Reliability**: Optimized the startup recovery phase with a safe 7-second default wait time, ensuring your meter data is fully recovered before counting new pulses. This prevents data loss on all hardware, including older Raspberry Pi models. Advanced users can adjust this via the new `mqtt_recovery_wait` configuration option.
- **Automatic Hardware Detection**: The app now automatically detects which meters are active by reading MQTT retained messages. It seamlessly supports both S0PCM-2 and S0PCM-5 hardware without any configuration changes.
- **Enhanced Logging**: Improved logging system provides clearer diagnostic information at all log levels, making it easier to troubleshoot issues when they occur.

### Added
- **Standalone Docker Mode**: You can now run the app in a standard Docker container outside of Home Assistant Supervisor, perfect for advanced users with custom setups or Home Assistant Container installations. See README for details.
- **Hardware Simulation Support**: Added `socket://` connection support for testing and development with simulated S0PCM hardware.
- **Comprehensive Testing**: Implemented extensive automated testing with unit tests, integration tests, and end-to-end verification to ensure rock-solid reliability and catch issues before they reach users.
- **Better Error Messages**: Error reporting has been significantly improved with more specific, actionable messages to help you quickly identify and resolve issues.

### Fixed
- **Code Quality**: Applied professional-grade code quality standards using modern Python tooling, ensuring a maintainable and reliable codebase.
- **Python 3.14 Compatibility**: Resolved compatibility issues with Python 3.14, future-proofing the app for upcoming Home Assistant releases.
- **Legacy Code Removal**: Completely removed all remnants of the deprecated `measurement.json` local storage system and outdated naming conventions.

## [2.3.6] - 2026-01-24
### Fixed
- **CI/CD Reliability**: Resolved a `PytestCacheWarning` in Docker/CI environments by disabling the pytest cache provider, preventing errors on read-only filesystems.

## [2.3.5] - 2026-01-24
### Added
- **Dependency Automation**: Performance and reliability improvements.

### Fixed
- **Test Suite Maintenance**: Restored the test suite to exactly 34 tests. Fixed a missing `threading` import and resolved platform-specific path assertion failures in the configuration tests.

## [2.3.4] - 2026-01-24
### Added
- **Advanced Repository Automation**: Fully implemented **Renovate Bot** with a custom configuration to track Home Assistant's `build.yaml` base images, Python requirements, Dockerfiles, and GitHub Actions.
- **Deep Directory Scanning**: Configured Renovate to explicitly search and monitor the `tests/` directory, surfacing previously hidden dependencies in `requirements-test.txt` and `Dockerfile.test`.
- **Automated Update Grouping**: Integrated best-practice presets for separating major releases and combining patch/minor updates to minimize PR noise.

### Fixed
- **CI/CD Maintenance**: Resolved a deprecation warning in the test workflow by updating the `codecov-action` input from `file` to `files`.

## [2.3.3] - 2026-01-24
### Added
- **Dependency Automation**: Initial integration of automated dependency tracking.

## [2.3.2] - 2026-01-24
### Security
- **GitHub Actions Hardening**: Added explicit `permissions: contents: read` to workflows to follow the principle of least privilege, reducing the attack surface in case of a compromised GITHUB_TOKEN.

## [2.3.1] - 2026-01-24
### Fixed
- **Dependency Synchronization**: Synchronized test dependencies with production (pinning `paho-mqtt` to `2.1.0`), ensuring the test suite validates against the exact same logic used in the live environment.
- **Documentation Polish**: Cleaned up outdated Python 3.11 references and "template" descriptions in `STATUS.md`, `README.md`, and `DOCKER_TESTING.md`.
- **CI/CD Alignment**: Updated GitHub Actions to trigger on `dev` branch pushes and verified Python 3.14 environment consistency.

## [2.3.0] - 2026-01-24
### Added
- **Comprehensive Test Suite**: Introduced a robust battery of **34 unit and integration tests** covering packet parsing, serial connection handling, MQTT client functionality, and configuration edge cases.
- **System Integration Tests**: Added verified thread loop testing to ensure the core processing engines initialize and terminate correctly.
- **Coverage Milestone**: Achieved **58% total test coverage** for the core application logic.
- **Dockerized Testing Environment**: Added `tests/Dockerfile.test` for guaranteed consistency between development and production environments.
- **CI/CD Integration**: Implemented GitHub Actions for automated quality assurance on every push.
- **Version Awareness**: Synchronized Python environments across all layers (Addon, Docker tests, and CI) on version 3.14.

### Changed
- **Modernized Core Logic**: Refactored `ReadConfig` and `ReadMeasurement` using modern Python idiomatic patterns, including `pathlib` for file operations and `fromisoformat` for date handling.
- **Unified Module Structure**: Renamed the main script from `s0pcm-reader.py` to `s0pcm_reader.py` to support standard Python imports without needing a wrapper.
- **Improved Reliability**: Refined logging and configuration loading to be idempotent and more robust against environment variations.

## [2.2.0] - 2026-01-21
### Removed
- **Legacy Code Cleanup**: Removed defunct `MigrateData` and `PushLegacyToMQTT` functions. The addon no longer reads from or writes to the public `/share/` directory.
- **Dead Logic**: Removed unreachable code for `dailystat` (daily text files), `include` (meter filtering), and legacy `configuration.json` loading.
- **Dependencies**: Removed unused `shutil` import.

### Changed
- **Code Organization**: Cleaned up vertical whitespace and improved internal code formatting.

## [2.1.3] - 2026-01-11
### Fixed
- **Date Recovery Bug**: Fixed a critical bug where the "today" counter would incorrectly reset to zero upon addon restart. This was caused by the recovery of a stale date from MQTT (often pushed during legacy data migration), which triggered a false "day changed" event. The addon now always initializes with the current system date on startup.

## [2.1.2] - 2026-01-11
### Fixed
- **Fuzzy Recovery for All Meters**: Fixed a bug where the fuzzy HA API recovery was artificially limited to only meters 1 and 2. All 5 meters can now benefit from the advanced fuzzy pattern matching during state recovery, ensuring no data loss for meters 3-5 when entities have been renamed in Home Assistant.

## [2.1.1] - 2026-01-11
### Added
- **UI Enhancements**: Added explicit default values to all configuration descriptions in the Home Assistant UI for better clarity.

## [2.1.0] - 2026-01-11
- **Stateless Architecture**: Completely removed the dependency on the local `measurement.json` file. All persistent data is now stored externally via MQTT retained messages and Home Assistant.
- **Dual-Layer State Recovery**: Implemented a robust recovery mechanism to prevent data loss. On startup, the addon first attempts to recover state from MQTT. If that fails, it performs a "Surgical Fallback" to the Home Assistant REST API.
- **Surgical HA API Recovery**: The fallback mechanism now uses advanced fuzzy pattern matching to find meter totals even if sensors have been renamed in Home Assistant. It includes strict exclusions (ignoring costs, energy prices, and unrelated sensors) and handles localized number formats (European thousand separators).
- **Dynamic Discovery**: Implemented on-the-fly MQTT discovery. The addon now detects new meters and name changes in real-time and immediately pushes discovery messages to Home Assistant. This ensures that S0PCM entities appear immediately even during a "blank slate" startup.
- **Startup Synchronization**: The serial reading process now waits for 7 seconds during the "State Recovery" phase, ensuring totals are fully loaded before counting new pulses. This prevents accidental 0-value resets.
- **Enhanced Documentation**: Added comprehensive sections on "Data Accuracy & Addon Downtime" and "State Recovery & Data Safety," including critical warnings about HA API limitations when sensors are "Unavailable."
- **Legacy Migration Support**: Reintroduced the read-only `/share/` directory mapping to ensure users upgrading from versions earlier than 2.0.0 can still successfully migrate their historical data.
- **Improved Configuration UI**: Added descriptive labels and helpful tooltips to all addon settings in Home Assistant, including a warning about the side effects of changing the MQTT Base Topic.

### Changed
- **Logging Refinement**: Removed misleading logs related to the defunct `measurement.json` and improved recovery phase transparency.

### Fixed
- **HA API Permissions**: Resolved 401 Unauthorized errors by adding the necessary `homeassistant_api` permission.
- **Recovery Reliability**: Fixed structural bugs in the fallback loop and ensured that meter totals of `0` are correctly recognized as valid states.
- **Internal Stability**: Hardened the global date initialization and ensured `MigrateData()` is correctly called on startup.
- **Migration Loop**: Fixed a bug where data migration would re-trigger on every restart because the read-only source files were still present in `/share/`.
- **Number Parsing**: Improved localized number parsing in the HA API recovery to handle US-style thousand separators (multiple commas).

## [2.0.1] - 2026-01-10
### Fixed
- **Data Migration**: Fixed a bug where legacy totals were not correctly migrated from `/share/s0pcm/` to the new private `/data/` internal storage because the migration function was not called on startup.
- **Historical Stats Preservation**: Enhanced migration logic to include `daily-*.txt` files.
- **Migration Robustness**: Added logic to ensure legacy data is restored even if a default `measurement.json` has already been generated by a previous v2.0.0 run.

## [2.0.0] - 2026-01-09
### Breaking Changes
- **Data Accessibility**: Measurement data has moved from the public `/share/s0pcm/` mapping to the addon's private `/data/` internal storage. This means you can no longer manually edit the measurement file via Samba/SSH. Use the new MQTT topics for naming meters and setting totals.
- **Removed Local Logging**: The local `s0pcm-reader.log` file has been removed. Logs are now exclusively available via the Home Assistant Addon console (stdout/stderr).

### Added
- **Native Configuration Entities**: Added `number` and `text` entities to Home Assistant. You can now rename meters and correct totals directly in the device page in Home Assistant, without needing to perform manual MQTT actions.
- **MQTT-Based State Recovery**: The addon now recovers meter totals, today's counts, and yesterday's counts from retained MQTT messages on startup if local data is missing. It now also rebuilds the Name-to-ID mapping from MQTT discovery messages, ensuring statistics stored under the meter's name are correctly recovered.
- **Remote Meter Naming**: Added support for setting meter names via MQTT (`name/set` topic). This replaces the need for manual file editing and automatically updates sensor names in Home Assistant through instant discovery refresh.
- **Automatic Data Migration**: Seamlessly migrates data from the legacy `/share/s0pcm/` location and converts YAML storage to the new JSON format.
- **Backup Advice**: Added detailed data safety and backup recommendations to `DOCS.md`.
- **Discovery Reliability**: Improved MQTT discovery by clearing previous configurations before publishing new ones, ensuring entity names update correctly in Home Assistant.
- **Force Startup Publish**: Addon now immediately publishes the current state upon connection to ensure all topics are populated.

### Changed
- **Modernized Architecture**: Removed legacy dependencies on `bashio`, `tempio`, and `config.sh`. The internal Python application was majorly refactored (including `TaskReadSerial` and `TaskDoMQTT`) to directly handle configuration, service discovery via Supervisor API, and graceful shutdowns (SIGINT/SIGTERM).
- **Private Data Storage**: Operational data (meter totals) is now stored in the addon's private `/data/` folder, protecting it from accidental external access.
- **JSON Storage**: Switched measurement data from YAML to JSON for better performance, faster updates, and unified format consistency.
- **Simplified Logging**: Removed local file logging and rotation logic. The addon now relies on Home Assistant's built-in console logging, preventing "log rotation storms" and reducing disk wear.
- **Simplified Startup**: Overhauled and simplified the `run` script and container initialization process.
- **Removed Legacy Example**: Deleted `configuration.json.example` as configuration is now fully managed via the Home Assistant UI.

### Fixed
- Fixed a race condition between the serial reader and MQTT handler that could cause "Set Total" commands (including setting to 0) to be ignored or overwritten by incoming serial data.
- Fixed a crash (`TypeError`) when clearing a meter name (setting it to empty) via MQTT.
- Fixed a `SyntaxWarning` in the MQTT recovery logic during discovery message parsing.
- Fixed recovery logic to prioritize the highest non-zero value found on MQTT, preventing stale data from overwriting newer statistics.
- Fixed a bug where meter names were not correctly restored during the MQTT recovery phase.
- Fixed energy dashboard spikes by removing redundant discovery purging on restart.

## [1.5.6] - 2026-01-06
### Changed
- Improved documentation clarity: refined configuration section headers, standardized MQTT topic placeholders, and clarified manual configuration examples.
- Added prominent security warning regarding unencrypted MQTT defaults and clarified TLS setup instructions.

## [1.5.5] - 2026-01-04
### Changed
- Harmonized note styles in `DOCS.md` to use the `[!NOTE]` blockquote format for better readability and consistency.

## [1.5.4] - 2026-01-04
### Fixed
- Fixed configuration defaults: Optional MQTT settings (mqtt_protocol, mqtt_discovery, mqtt_discovery_prefix, mqtt_retain, mqtt_split_topic) are now hidden under "Show unused optional configuration options" for a cleaner UI, while still applying correct defaults (5.0, true, homeassistant, true, true respectively) when not explicitly set.
- Changed default log_level from "warning" to "info" to match the UI default.

### Changed
- Updated DOCS.md with comprehensive configuration documentation including all optional parameters organized by category (General, Connection Settings, Advanced MQTT Settings, Security Settings) with their correct default values clearly documented.

## [1.5.3] - 2026-01-03
### Changed
- Moved Status entity to Diagnostic category in Home Assistant for better organization alongside other diagnostic sensors.

## [1.5.2] - 2026-01-03
### Changed
- Improved error sensor clarity: The error sensor now displays "No Error" instead of an empty value when the system is operating normally.

## [1.5.1] - 2026-01-03
### Added
- Expanded MQTT information: added a new `base_topic/info` topic containing addon version, hardware firmware, startup time, uptime, and serial port.
- Added MQTT Auto-Discovery for the new info sensor, appearing as a diagnostic entity in Home Assistant.
- Enhanced error reporting: converted several non-fatal logger errors (invalid dates, parsing issues, TLS fallback) to use the MQTT error topic.

## [1.5.0] - 2026-01-03
### Added
- Implemented real-time MQTT error publishing to `base_topic/error`.
- Added MQTT Auto-Discovery for the error sensor, making it automatically appear in Home Assistant as a diagnostic entity.
- Improved MQTT loop responsiveness: the script now immediately publishes updates and handles errors upon connection, and reacts instantly to changes even with long publication intervals.

## [1.4.1] - 2026-01-03
### Changed
- Overhauled and reorganized `README.md` and `DOCS.md` for better clarity and Home Assistant UI integration.

## [1.4.0] - 2026-01-03
### Added
- Implemented robust MQTT TLS support with automatic fallback to plain connections if TLS fails.
- Disabled TLS certificate verification and hostname checking by default to improve compatibility with self-signed certificates.
- Added support for external MQTT brokers with manual host, username, and password configuration options.
- Added support for manual MQTT Client ID configuration.
- Standardized MQTT base topic default to `s0pcmreader` across all files and exposed it as a UI configuration option.
- Exposed advanced MQTT parameters including Protocol version, Discovery (prefix and toggle), Retention, and Split Topic settings.
- Added configuration options for encrypted and unencrypted MQTT ports with automatic port swapping during fallback.
- Exposed TLS, Device, and Log Level options in the Home Assistant addon configuration UI for easier management.
- Added MQTT TLS documentation and HA UI configuration instructions.

## [1.3.2] - 2026-01-03
### Added
- Implemented automatic version syncing between `config.yaml` and the Python script at runtime.

## [1.3.1] - 2026-01-03
### Changed
- Fixed security issue where MQTT password was visible in debug logs.
- Updated error message to point to the new set totals method via MQTT and Actions in Home Assistant, with a reference to the documentation.


## [1.3.0] - 2026-01-02
### Added
- Added MQTT Discovery for the status topic, exposing it as a binary sensor.

## [1.2.0] - 2026-01-02
### Added
- Added ability to set meter totals via MQTT set command.

## [1.1.0] - 2026-01-02
### Added
- Added watchdog support using S6 overlay, the addon will now automatically restart if the python script crashes.
- Updated documentation to reflect watchdog behavior.

## [1.0.0] - 2026-01-02
### Added
- Added MQTT Discovery support, this will automatically add the S0PCM Reader to Home Assistant with the relevant entities.

## [0.15.1] - 2025-12-20
### Changed
- Changed base image from 3.14-alpine3.22 to 3.14-alpine3.23

## [0.15.0] - 2025-12-03
### Removed
- Removed support for 32 bit systems as Home Assistant doesn't support them anymore see https://www.home-assistant.io/blog/2025/05/22/deprecating-core-and-supervised-installation-methods-and-32-bit-systems/ for more info.

## [0.14.0] - 2025-11-09
### Changed
- Changed the version to 0.14.0 as 0.13.0 gave me bad luck, all good now

## [0.13.7] - 2025-11-09
### Fixed
- Fixed with CRLF line endings, coverted to LF fixes #23

## [0.13.6] - 2025-11-09
### Fixed
- Fixed with CRLF line endings, coverted to LF fixes #23

## [0.13.5] - 2025-11-09
### Fixed
- Fixed issue with executables not being executable

## [0.13.4] - 2025-11-09
### Removed
- Removed deprecated codenotary field

## [0.13.3] - 2025-11-09
### Removed
- Removed deprecated codenotary field

## [0.13.2] - 2025-11-09
### Removed
- Removed deprecated codenotary field

## [0.13.1] - 2025-11-08
### Removed
- Removed deprecated codenotary field

## [0.13.0] - 2025-11-08
### Changed
- Changed base image from 3.13-alpine3.22 to 3.14-alpine3.22 for aarch64 and amd64 only
### Deprecated
- With the release of Home Assistant 2025.12 support for armhf, armv7 an i386 will be dropped and this addon will remove support for them in the future as well.
  Please update your environment to either aarch64 or amd64.
  More info https://www.home-assistant.io/blog/2025/05/22/deprecating-core-and-supervised-installation-methods-and-32-bit-systems/

## [0.12.0] - 2025-10-02
### Changed
- Bump pyyaml from 6.0.2 to 6.0.3

## [0.11.0] - 2025-06-25
### Changed
- Changed base image from 3.13-alpine3.21 to 3.13-alpine3.22

## [0.10.1] - 2025-01-04
### Changed
- Update README.md

## [0.10.0] - 2024-12-14
### Changed
- Changed base image from 3.13-alpine3.20 to 3.13-alpine3.21

## [0.9.0] - 2024-11-09
### Changed
- Changed base image from 3.12-alpine3.20 to 3.13-alpine3.20

## [0.8.9] - 2024-08-31
### Fixed
- Add 'network' to apparmor to fix the issue with Debian 12 and HA Supervised, closes #20

## [0.8.7] - 2024-08-12
### Changed
- Bump pyyaml from 6.0.1 to 6.0.2

## [0.8.6] - 2024-05-26
### Changed
- Changed base image from 3.12-alpine3.19 to 3.12-alpine3.20

## [0.8.5] - 2024-05-06
### Changed
- Bump paho-mqtt from 2.0.0 to 2.1.0
- Fixed an issue which prevented the addon to get the username and password from Home Assistant, closes #17
- Added logging to see authentication issues for MQTT

## [0.8.4] - 2024-04-07
### Changed
- Improved handling an empty 'measurement.yaml' file

## [0.8.3] - 2024-04-06
### Added
- Added a check to prevent 'NoneType' is not iterable errors

## [0.8.2] - 2024-02-17
### Changed
- Removed sys from imports as no longer used

### Added
- Added more logging information to the log for the addon and for the Python script

## [0.8.0] - 2024-02-12
### Added
- Added support for MQTTv5

## [0.7.0] - 2024-02-12
### Changed
- Bump paho-mqtt from 1.6.1 to 2.0.0
- Added 'mqtt.CallbackAPIVersion.VERSION1'to Client() to support paho-mqtt 2.0.0

## [0.6.4] - 2023-12-15
### Changed
- Changed base image from 3.12-alpine3.18 to 3.12-alpine3.19

## [0.6.3] - 2023-11-04
### Added
- Added codenotary signing

## [0.6.2] - 2023-10-26
### Changed
- Remove args from build.yaml

## [0.6.1] - 2023-10-25
### Changed
- Changed base image from 3.11-alpine3.18 to 3.12-alpine3.18
- Bump some args versions

## [0.6.0] - 2023-07-23
### Fixed
- Updated requirements.txt to fix #9

## [0.5.0] - 2023-06-11
### Changed
- Changed base image from 3.10-alpine3.17 to 3.11-alpine3.18

## [0.4.0] - 2023-04-23
### Changed
- Changed base image from 3.9-alpine3.16 to 3.10-alpine3.17
- Updated dependencies

## [0.3.13] - 2023-01-09
### Fixed
- Fixed permissions issue introduced in 0.3.12

## [0.3.12] - 2023-01-09
### Changed
- Changed example YAML code for Home Assistant to show a different use case as well (thanks @wiljums)

## [0.3.11] - 2022-11-05
### Changed
- Changed example YAML code for Home Assistant to add support for the water meter in the Energy Dashboard (requires Home Assistant 2022.11 or higher)

## [0.3.10] - 2022-06-24
### Changed
- Changed example YAML code for Home Assistant because of new MQTT scheme

## [0.3.9] - 2022-06-22
### Changed
- Changed file permissions to make scripts executable

## [0.3.8] - 2022-06-22
### Changed
- Bump version to 0.3.8

## [0.3.7] - 2022-06-22
### Changed
- Bump version to 0.3.7

## [0.3.6] - 2022-06-22
### Changed
- Updated base image from v3.14 to v3.16
- Made changes to support S6-Overlay v3

## [0.3.5] - 2021-12-29
### Added
- Added URL to Github repository

## [0.3.4] - 2021-12-24
### Changed
- Moved installation instructions back to README.md

## [0.3.3] - 2021-12-24
### Added
- Added DOCS.md for documentation

## [0.3.2] - 2021-12-24
### Added
- Added apparmor.txt file for increased security

### Removed
- Removed dailystat from s0pcm_config.conf, this means we no longer get a CSV file with the daily count

## [0.3.1] - 2021-12-23
### Fixed
- Fixed a bug that caused the Add-on to fail after rebooting Home Assistant (https://github.com/darkrain-nl/home-assistant-addon-s0pcm-reader/issues/3)

## [0.3.0] - 2021-12-23
### Changed
- Changed data store folder to /share/s0pcm to make it persistant (not sure if this is the best way...)

## [0.2.0] - 2021-12-22
### Added
- make it possible to use the 5 meter version as well

## [0.1.0] - 2021-12-22
### Added
- Initial local test version

[Unreleased]:
[0.2.0]: First version on Github
[0.1.0]: Local first test
