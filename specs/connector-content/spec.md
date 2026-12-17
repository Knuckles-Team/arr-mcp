# CONN-ARR-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.media.arr-mcp — arr-mcp

Owner: arr-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `arr-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `arr-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-ARR-MCP-CONNECTOR-CONTENT-R002` (the connector ontology redeclares no core class) is exercised, **Then** the ontology declares classes only in the arr namespace.
3. **Given** the connector is configured, **When** the behaviour of row `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
4. **Given** the connector is configured, **When** the behaviour of row `CONN-ARR-MCP-CONNECTOR-CONTENT-R003` (pack extends only the core ontology) is exercised, **Then** no core class or property is redeclared and no retired IRI base remains. Test: `tests/test_pack_extends_core.py::test_pack_declares_no_core_term`.

### Edge Cases

- If `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-ARR-MCP-CONNECTOR-CONTENT-R002` is not met, its proving test fails: the connector ontology redeclares no core class.
- If `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-ARR-MCP-CONNECTOR-CONTENT-R003` is not met, its proving test fails: pack extends only the core ontology.

## Requirements

- **FR-001**: Default content. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: The connector ontology redeclares no core class. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R002`.
- **FR-003**: Default content. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R001`.
- **FR-004**: Pack extends only the core ontology. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R003`.
- **FR-005**: Arr Suite Operator agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R006`.
- **FR-006**: Download Monitor agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R007`.
- **FR-007**: Indexer Maintainer agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R008`.
- **FR-008**: Media Librarian agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R009`.
- **FR-009**: Media Request Manager agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R010`.
- **FR-010**: Subtitle Curator agent. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R011`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: The connector ontology redeclares no core class. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R002`.
- **SC-003**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R001`.
- **SC-004**: No pack term redeclares a core term and no retired IRI base remains. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R003`.
- **SC-005**: The prompt `arr_operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R006`.
- **SC-006**: The prompt `download_monitor` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R007`.
- **SC-007**: The prompt `indexer_maintainer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R008`.
- **SC-008**: The prompt `media_librarian` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R009`.
- **SC-009**: The prompt `request_manager` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R010`.
- **SC-010**: The prompt `subtitle_curator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-ARR-MCP-CONNECTOR-CONTENT-R011`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R003` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-ARR-MCP-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The arr-mcp connector's served record classes join with the classes other fleet connectors serve through the identities below. Each competency question joins a class this connector serves with a declared core class the fleet's queries read.

### CQ-1 Which served suite app records do the fleet's application queries cover?

- Join keys: the served suite app identity to the application catalog it rolls up onto.
- OWL: :SuiteApp rdfs:subClassOf core:Application.
- SHACL: every served suite app resolves to its declared core:Application parent.
- UQL: SELECT ?x WHERE { ?x a arr:SuiteApp }.

### CQ-2 Which served app instance records do the fleet's asset instance queries cover?

- Join keys: the served app instance identity to the asset instance catalog it rolls up onto.
- OWL: :AppInstance rdfs:subClassOf core:AssetInstance.
- SHACL: every served app instance resolves to its declared core:AssetInstance parent.
- UQL: SELECT ?x WHERE { ?x a arr:AppInstance }.

### CQ-3 Which served library records do the fleet's media library queries cover?

- Join keys: the served library identity to the media library catalog it rolls up onto.
- OWL: :Library rdfs:subClassOf core:MediaLibrary.
- SHACL: every served library resolves to its declared core:MediaLibrary parent.
- UQL: SELECT ?x WHERE { ?x a arr:Library }.
