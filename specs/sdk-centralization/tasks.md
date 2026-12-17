# CONN-ARR-MCP-SDK-CENTRALIZATION — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [ ] T001 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R001 Capabilities come from the SDK (rollup).
- [ ] T002 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R001.1 Governed client.
- [ ] T003 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R001.2 TLS profile only.
- [ ] T004 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R001.3 Same behaviour.
- [ ] T005 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R001.4 SDK floor.
- [ ] T006 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R002 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [x] T007 [US1] CONN-ARR-MCP-SDK-CENTRALIZATION-R003 Run on the scion-sdk the connector declares: bind the installed-version test.
