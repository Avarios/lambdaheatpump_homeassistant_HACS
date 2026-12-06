# Bronze quality-scale audit

This is a self-assessment of the custom integration against the Home Assistant
[Bronze rules](https://contributors.home-assistant.io/core/quality-scale/rules/),
not an official Home Assistant quality rating. The Core rules also assume a Core
integration and its accompanying official documentation and brands submissions.

| Rule | Assessment and evidence |
| --- | --- |
| action-setup | Not applicable: no integration-specific actions are registered. Button and switch use Home Assistant's standard actions. |
| appropriate-polling | New entries use a 30-second coordinator interval and do not ask for it in the flow. A legacy configured interval is retained for existing installations. |
| brands | **Outstanding for Core:** local `brand/` icon assets exist, but no icon and logo have been submitted to the Home Assistant brands repository. |
| common-modules | Shared entity and coordinator classes are in `entity.py` and `coordinator.py`. |
| config-flow | User, options and reconfiguration flows are provided. |
| config-flow-test-coverage | CI requires 100% statement coverage of `config_flow.py`; tests cover connection failures and recovery, validation, options and reconfiguration. A smoke check also uses Home Assistant's real flow classes. Full Core-style flow-manager tests for every individual validation-error recovery remain outstanding. |
| dependency-transparency | The runtime dependency is explicitly pinned in `manifest.json`. |
| docs-actions | Not applicable: no integration-specific actions. |
| docs-conditions | Not applicable: no integration-specific conditions. |
| docs-high-level-description | The README describes local Modbus integration, monitoring and control capabilities. An official home-assistant.io integration page does not exist. |
| docs-installation-instructions | README covers HACS/Marketplace, manual installation and configuration. An official home-assistant.io page does not exist. |
| docs-removal-instructions | README explains removal of the entry and installed files. An official home-assistant.io page does not exist. |
| docs-triggers | Not applicable: no integration-specific automation triggers. The hot-water button is an entity, not a custom automation trigger. |
| entity-event-setup | Entities use Home Assistant's `CoordinatorEntity` subscription lifecycle; there are no separate entity event subscriptions. |
| entity-unique-id | All entities derive a unique ID from entry, module, instance and register; special controls use suffixes. Existing IDs are preserved. |
| has-entity-name | Base entities use `has_entity_name`; entity names are relative to the device name. |
| runtime-data | Coordinator and Modbus client are held in typed `ConfigEntry.runtime_data`. |
| test-before-configure | User and reconfiguration flows connect and read heat-pump holding register 1000 before accepting the input. |
| test-before-setup | Setup connects and completes the first coordinator refresh before forwarding platforms. |
| unique-config-entry | Duplicate host and port data are rejected. The protocol does not expose a confirmed stable hardware identifier; the same device entered through different addresses cannot be reliably detected. Existing entry IDs remain unchanged. |

The local README and assets make the integration usable as a custom integration;
they do not replace the official Core documentation and brand submissions.

## Selected Silver rules

| Rule | Assessment and evidence |
| --- | --- |
| test-coverage | CI measures every integration module: more than 95% per module and 100% for the config flow. The tests include real Home Assistant coordinator and Modbus simulator smoke checks. |
| parallel-updates | All platforms declare a limit; read-only coordinator platforms use 0 and writable platforms use 1. Modbus calls are also serialized by a shared client lock. |
| log-when-unavailable | Connection failures use `UpdateFailedUnreachable`; Home Assistant's coordinator logs the first loss and recovery at info. Reconnect and repeated read details are debug-level. The real coordinator is tested for repeated failure and recovery. |
| config-entry-unloading | Platforms unload before the refresh task is cancelled and awaited and the Modbus connection is closed. Failed platform unload preserves resources; cleanup runs even if the task fails. |
| docs-installation-parameters | README documents all setup fields, defaults, ranges and prerequisites. An official home-assistant.io page does not exist. |

This covers only the five Silver rules requested; it is not an official Silver rating.
