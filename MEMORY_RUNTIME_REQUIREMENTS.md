# FPEI Memory Runtime Requirements

**Status:** Draft requirements for review
**Scope:** Bounded active memory, hierarchical indexes, offline consolidation,
and lazy reconstruction of fast state
**Implementation status:** Requirements only; no runtime code or experiments
are specified here.

## 1. Purpose and scope

The runtime will manage episode memory without making the active working set
the only copy of an experience. It will separate:

1. A durable **core** containing the representation permitted by the
   experiment condition.
2. A bounded **active set** containing recently or currently needed memory
   state.
3. Rebuildable **indexes and caches** that accelerate access but are not
   authoritative evidence.
4. Versioned **consolidation outputs** derived from an immutable input
   snapshot.

This layer does not, by itself, implement natural-language understanding,
neural compression, a general world model, or a complete answer decoder.
Unsupported query types must remain explicitly unsupported rather than being
silently answered by a fallback.

## 2. Data source and evaluation boundaries

The dataset currently present in this repository is **not approved for this
work**. Do not read, scan, load, index, process, or use it for requirements
validation or experiments unless the user explicitly reauthorizes it. No
dataset processing or experiment is part of this requirements phase.

The project owner will select and obtain any external corpus before it is used.
The runtime requirements must remain dataset-agnostic until that corpus and its
filtered subset are agreed.

For any subsequently approved corpus:

- **MUST** document its provenance, license/access terms, schema, and exact
  filtered subset before ingestion.
- **MUST** distinguish model-visible observations from labels, answer keys,
  hidden relations, and other evaluation-only fields.
- **MUST** keep evaluation-only fields outside encoding, retrieval,
  consolidation, lazy rebuild, and answer generation. Scoring may use them
  only after predictions are fixed.
- **MUST** record the source version, filtering rules, split, and configuration
  for every core and index version.
- **MUST** use group-aware held-out splits appropriate to the corpus (for
  example, participant, session, or scenario groups) and reserve the final
  test split from all tuning.
- **MUST NOT** claim generalization beyond the groups, populations, tasks, or
  domains actually represented in the selected evaluation.

## 3. Durable core and storage accounting

The core is the source of truth for rebuilding disposable fast state. Its
contents depend on the experimental condition:

- A full-input reference condition may retain the permitted visible input.
- A compressed condition may retain only its declared compact memory,
  assignments/routing metadata, and shared inference artifacts.

For a B2-IS-style compressed condition:

- **MUST NOT** retain or consult source content excluded by that condition,
  evaluation-only records, hidden labels/mappings, or an uncounted copy of the
  original input after encoding.
- **MUST** include every persistent, data-derived or learned artifact needed
  for inference in storage accounting, including indexes and shared inference
  packages.
- **MUST** report durable core, index, shared package, persisted cache, and
  transient peak memory separately.
- **MUST** leave approved source data immutable.

The core format and model parameters are not selected by this requirements
draft. In particular, B2-IS slot count, latent dimension, precision, assignment
method, decoder, and task-answer mechanism remain separate specification gates.

## 4. Bounded active set

The active set is a cache of state reconstructed from the durable core; it is
not the forgetting policy for the durable core.

- **MUST** enforce both a configured maximum number of active records and a
  configured maximum serialized byte count.
- **MUST** count active payload, provenance/routing metadata, and per-entry
  index overhead against the configured active-set limit.
- **MUST** evict only active/cache state. Eviction must not delete or alter the
  durable core.
- **MUST** permit an evicted episode to be reloaded lazily from the permitted
  core representation.
- **MUST** fail clearly if required limits are absent or invalid; it must not
  silently substitute an unbounded setting.
- **MUST** make eviction and tie-breaking deterministic for the same access
  history and configuration.

**Proposed first baseline:** least-recently-used eviction, with stable episode
ID as the tie-breaker. This is a simple control, not a claim that recency is
the best long-term memory policy. A utility-based policy can be compared later.

The actual item and byte limits are **TBD** until a target workload and memory
budget are supplied. They must be configuration, not constants inferred from
corpus size.

## 5. Hierarchical indexing

The initial index hierarchy is:

1. **Collection/split namespace**: identifies the approved corpus version and
   isolated evaluation split.
2. **Episode**: keyed by a stable episode identifier defined by the selected
   corpus adapter.
3. **Event or retained-memory item**: keyed by a stable source identifier and
   carrying only metadata allowed by the active experiment condition.

Secondary indexes may organize visible metadata such as timestamp, fragment
type, or explicitly available relationships. Any derived summary or grouping
is a routing aid, not independent evidence.

- **MUST** keep parent/child IDs and source episode provenance for every index
  entry.
- **MUST** resolve every returned evidence item to a permitted leaf-level
  source ID.
- **MUST** keep summaries and index nodes distinguishable from observed
  fragments and reconstructed content.
- **MUST** route requests using explicit identifiers and constraints from the
  selected task/query contract.
- **MUST** restrict a request to its explicitly authorized episodes or
  participants; wider corpus search requires a separately specified and
  evaluated query contract.
- **MUST** include persistent index bytes in storage accounting.

The selected corpus adapter must declare which event fields are visible and
which are evaluation-only. Entity, temporal, or causal indexes must not be
built from hidden labels. Any extracted relation must be labeled as derived
and retain provenance to the visible source records that support it.

## 6. Offline consolidation

Consolidation is a controlled offline operation over a frozen, versioned
snapshot.

- **MUST** run as an explicit command or scheduled job with a declared input
  version and configuration; it must not mutate memory during query handling.
- **MUST** write a new, versioned output and manifest rather than modifying the
  source snapshot in place.
- **MUST** be deterministic for the same input snapshot, configuration, and
  declared seed.
- **MUST** be idempotent: repeating a run with identical inputs must not
  create additional semantic changes.
- **MUST** preserve source IDs and provenance for every retained or derived
  item.
- **MUST** keep original core versions available for rollback.
- **MUST NOT** promote a summary, inference, or simulation to an observed fact.
- **MUST NOT** read evaluation-only fields or disallowed source representations
  when consolidating a compressed condition.

**First baseline scope:** consolidate or rebuild indexes and routing
structures only. Destructive forgetting, learned summaries, and merging
episode-specific facts are out of scope until separate retention and
reconstruction requirements are approved.

## 7. Lazy rebuilding of fast state

- **MUST** rebuild missing active entries and derived indexes from the
  permitted durable core only.
- **MUST** rebuild only the episodes required by the authorized query; it must
  not load the entire corpus into active memory unless the query contract
  explicitly requires it.
- **MUST** tag each derived cache with the core version, schema version, and
  configuration fingerprint used to create it.
- **MUST** invalidate or rebuild stale cache entries when any of those versions
  differ.
- **MUST** write rebuilt state atomically so an interrupted rebuild cannot
  appear complete.
- **MUST** produce the same routing and evidence IDs after a clean rebuild
  from the same core version and configuration.
- **MUST** surface corruption or unsupported rebuilds explicitly. It must not
  fall back to source text, raw episodes, or ground truth.

## 8. Query and result contract

Each result must contain:

```text
query_id
answer
status
evidence_ids[]
source_episode_ids[]
```

- `status` must distinguish an answered result from at least
  `insufficient_evidence`.
- Unknown episode IDs, absent partner memories, malformed queries, and
  unsupported task types must return a clear error or task-appropriate
  abstention.
- Evidence IDs must refer to retained, model-visible source records. Do not
  manufacture provenance.
- Cross-episode answers using both memories must identify both source episode
  IDs.
- Retrieval must not cross partition boundaries.
- Task types not supported by the selected representation must fail
  explicitly; they must not use a more permissive baseline as a hidden
  fallback.

This contract defines traceable outputs and explicit abstention; it does not
claim that any selected representation can answer arbitrary natural-language
queries.

## 9. Acceptance criteria

The implementation is ready for an initial controlled evaluation only when
tests establish all of the following:

1. The active set never exceeds either configured limit after insertion,
   eviction, lazy reload, or restart.
2. Eviction removes cache state only; the same item can be reloaded from the
   permitted core with its provenance intact.
3. Every index result resolves to a permitted fragment or retained-memory item
   and its source episode.
4. Current within-episode and pairwise cross-episode routing reads only the
   named episode IDs.
5. Unknown IDs, missing evidence, unsupported tasks, and partition mismatches
   do not trigger silent fallback.
6. Consolidation leaves its input snapshot unchanged; repeated identical runs
   produce equivalent output and manifests.
7. Ground-truth access is isolated to the scoring stage and is testable by
   making oracle files unavailable to the runtime.
8. A clean process can discard all disposable fast state and rebuild the
   required state from the permitted core.
9. Storage reports enumerate every retained artifact and distinguish
   persistent bytes from transient memory.
10. The approved corpus's development, validation, and test groups are not
    mixed; final test results are not used to tune policies or thresholds.

No latency, storage-reduction, or accuracy improvement claim is authorized
until the baseline, workload, measurement procedure, and comparison are
specified and run.

## 10. Values and materials still required

### Project decisions needed before implementation

- Maximum active records and bytes, and whether the byte cap targets serialized
  data, resident memory, or both.
- Whether LRU is accepted as the first eviction baseline or a different
  deterministic rule is required.
- Target machine/runtime and acceptable query, rebuild, and consolidation
  latency/resource budgets.
- Whether the first implementation is a full-input reference condition,
  compressed B2-IS condition, or both.
- The compact core representation and, for B2-IS, its unresolved model/query
  parameters and task-answer mechanism.

Until supplied, limits must remain required configuration values or explicit
`TBD`; they must not be guessed from dataset counts or tuned on the test split.

### External materials

- No external dataset is needed to write or implement the data-independent
  cache, index, consolidation, and provenance mechanics. An approved external
  episodic corpus **is required** before evaluating memory quality,
  reconstruction, cross-episode reasoning, or generalization. The user will
  obtain and filter that corpus; do not substitute the repository's existing
  dataset.
- For the selected corpus, the minimum useful material is:
  - episodic records with stable episode/event IDs and temporal metadata;
  - a documented, filterable model-visible input view;
  - task queries with answer labels and evidence/provenance annotations kept
    separately for scoring;
  - appropriate group identifiers for leakage-resistant train/development/
    validation/test splits;
  - license, access, consent, and privacy conditions, especially for human
    participant data.
- For future neural alignment research, an additional neuroscience corpus
  would need event-aligned behavioral annotations and modality-specific
  metadata (for example, acquisition and timing information). It is not
  required for the initial memory-runtime mechanics.
- The new repository currently has no source code, tests, or dependency
  manifest. Implementation must therefore be created in this repository or
  explicitly ported from the prior FPEI-CLM codebase.
- A semantic embedding model, LLM, or vector database is optional and not
  needed for the initial exact-ID hierarchy. If later required, select its
  model/version, license, local weights or API access, and resource budget
  before implementation.
