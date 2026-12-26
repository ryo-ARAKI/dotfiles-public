---
name: pack-research-results
description: Package saved research results, verify received data with or without integration, or draft transfer instructions. Excludes new calculations, figure creation, report writing and editable figure bundles.
---

# Package and Integrate Saved Research Results

Prepare saved numerical inputs that a recipient can verify, regroup, and later plot while retaining individual values, scientific conditions, and provenance.
For transfer preparation, select the data bundle needed for the requested operations; keep other originals at source with traceable identities and omission reasons.

## Select the Requested Operation

| Operation | Inputs and output | Read |
| --- | --- | --- |
| **Instructions only** | Inspect available local loaders and requirements; return a copyable request with target, individual values, selection/retention rules, conditions, verification, and done-when. Mark remote facts for the recipient to discover. Do not connect, package, or transfer just to draft instructions. | [Data contract](references/data-contract.md); also the receiver procedure below when drafting receipt/integration instructions. |
| **Sender packaging** | From authoritative saved results and recipient requirements, select, assemble, verify, and seal a new transfer bundle. Preserve source originals and prior packages. | [Data contract](references/data-contract.md), including selection, extraction, current inventory, and sealing. |
| **Receipt or integration** | Check the received archive or directory against the supplied inventory and hashes in a candidate area. Stop after verification for receipt alone. Integrate only when requested. | [Values and provenance](references/data-contract.md#values-conditions-and-provenance), [current inventory](references/data-contract.md#current-inventory-and-historical-evidence), [scope checks](references/data-contract.md#verify-the-declared-scope) and [receiver procedure](references/receive-and-integrate.md) for conflict detection, reuse and recoverable adoption. |

Start only the requested operations within current authority.
Packaging/integration does not grant permission for transfer, remote access, deletion, untracking/history changes, other Git writes, deployment, environment installation, or new scientific computation.
Preserve existing user edits and same-named outputs; use a separate candidate rather than overwriting them.
Keep host names, personal paths, and numerical analysis conditions task-specific.

## Shared Decision Boundaries

Use the existing recipient schema, loader, selectors, and provenance formats.
The default scope is saved-value reading, arithmetic regrouping, validation, and preparation for later plotting; scientific recomputation requires separately agreed inputs and environment.
The data contract owns the detailed scientific checks, precision, original sidecars, signed sums, uncertainty definitions, row/partition identities, extraction mappings, and reproduction limits.
Do not collapse individual estimates to averages or silently unify conditions and estimator versions.

Describe the current adopted-input inventory in the existing inventory or equivalent, distinct from original delivery manifests and verification history.
Distinguish historical producer validation, checks executed now, and external facts not checked.
Successful packaging or a completed derived analysis does not make a partial source dataset complete.
Validate promised local operations after relocation; omitted upstream originals and independent re-extraction remain separate verification limits.

## Completion Evidence

- **Instructions only:** return the copyable request and its scope/done-when, distinguishing observed local facts from remote discovery tasks. Instructions are the deliverable; no packaging or transfer is implied.
- **Sender packaging:** return the final archive absolute path, size/SHA-256, delivered coverage, selection/omission record, verification commands/results including fresh extraction, and external dependencies or unresolved items.
- **Receipt or integration:** report receipt evidence, original location or retention status, read/selection/arithmetic checks, conflicts or missing inputs, and external limits. For integration, also report adopted inputs, reused sources and the current inventory. Failed candidates remain unadopted with previous inputs and user edits preserved.

Report preparation, actual transfer, receipt verification, and integration separately, along with planned, delivered, and adopted coverage.
Figure production, report writing, and portable editable figure packaging remain subsequent tasks with their own requested scope.
