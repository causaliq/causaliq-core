# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **The `volatile` metadata block** - schema version 2 gains a fifth,
  optional block for values about how an execution went rather than what
  it produced: an action-measured clock, a run identifier, a resource
  figure. `build_metadata(volatile=...)` accepts it, `split_metadata`
  returns it as `MetadataParts.volatile`, and it is written as `{}` when
  no one declares it, so an envelope written before the block existed
  reads back unchanged. No schema version bump. A comparison can then
  ignore the block wholesale instead of carrying a list of field names.
  `ActionMetadata` is unchanged, because a declared `TypedDict` key is a
  required one and most providers never need the block.

### Fixed

- **Concurrent writers of one cache** - `TokenCache.get_or_create_token` adds
  a token only when it is absent (`ON CONFLICT … DO NOTHING`) and reads its id
  back, so a second process or job whose dictionary was loaded before the
  token existed no longer fails on the unique index. Writers wait for a lock
  another connection holds (`PRAGMA busy_timeout`, 5 s) instead of failing,
  and opening a new cache file retries the switch to write-ahead logging,
  which SQLite reports as `database is locked` without applying that timeout
- **Documentation build** - the `docs` extra pins `mkdocstrings==1.0.8` and
  `mkdocstrings-python==2.0.11` for Python 3.11 and later. `mkdocstrings`
  0.30.1 failed to render any page because `pymdown-extensions`, which
  `mkdocs-material` pulls in, now requires the Markdown instance in the
  highlighter.

## [0.8.0 R and Java Integration] - 2026-11-30

### Added
- `write_r_datafile()` and `datafile_to_r_code()` in `causaliq_core.r` - hand
  a sample to R as a temporary CSV datafile instead of generated R source
  literals. `datafile_to_r_code()` maps node types to R `colClasses`
  (`factor` for categorical, `numeric` for continuous) and keeps column names
  verbatim.
- `relax_filter_literals()` in `causaliq_core.utils` - rewrites bare
  right-hand values in filter expressions as string literals, so
  `status == ok` and `network in [asia, cancer]` work without quoting
  while names reserved for workflow parameters stay references.

### Changed
- **Breaking metadata envelope change** - the action metadata block `inputs`
  is now `parameters`, and provenance records `started` (local ISO 8601 time
  with an offset and second precision) and `elapsed` (seconds) instead of
  `started_at`, `finished_at` and `duration_seconds`. Obsolete provenance
  keys are not carried forward when metadata is normalised.
- revised ActionPatterns: PRODUCE, MAP and AGGRGATE
- Internal restructuring so that every module and method meets the CausalIQ
  code policy: long methods were split into private helpers, and larger
  modules were decomposed into sub-modules that re-export the original names.
  The public API and behaviour are unchanged.
- Python 3.14 is now supported and tested in CI, and the default development
  interpreter is Python 3.12. The R and Java integration workflows run on
  Python 3.12.

### Deprecated
- Nothing yet

### Removed
- `ActionPattern.UPDATE` and `ActionPattern.NOCACHES`. Actions now declare
  only `CREATE` (writes a workflow cache without reading one) or
  `AGGREGATE` (reads a workflow cache and writes one); steps that write
  plain files run once under the output-driven run-once rule.
- Python 3.9 support: `requires-python` is now `>=3.10`, and the development
  environments, CI matrix and generated scripts cover Python 3.10 to 3.14.

### Fixed
- **Numeric categorical values in CPT fitting** - pandas and NumPy scalar
  categories such as `np.int64` are normalised to strings when fitting
  CPTs, so numeric CSV categories produce consistent CPT values and
  generated cases across pandas versions.
- **R data transfer cost** - `data_to_r_dataframe()` writes one R literal per
  sample value, and the R parser turns each literal into its own vector, so
  cost grew faster than the sample size (54 s to parse an 8-variable sample
  of 100,000 rows). Callers now use `write_r_datafile()` with
  `datafile_to_r_code()`, which R parses linearly: 0.2 s for the same sample
  and 1.3 s at 1,000,000 rows.

### Security
- Nothing yet

## [0.7.0 Randomised Filters] - 2026-04-10

### Added
- `random()` function support in filter expressions for random sampling
  of cache entries

## [0.6.0 Optimal DAG] - 2026-03-26

### Added
- `GreedyDAGResult` and `PDG.to_dag_greedy()` for greedy optimal DAG extraction from PDG
- `ActionPattern` enum for workflow action execution patterns (CREATE, UPDATE, AGGREGATE)
- Template method pattern for `CausalIQActionProvider` with `validate_parameters()` hook

### Fixed
- Precision errors when checking probabilities sum to 1 in PDGs (1e-6 tolerance)
- Improved error message when action parameter is missing
- Corrected variable name in sports test data file

## [0.5.0 Aggregation Workflows] - 2026-03-01

### Added
- Probabilistic Dependency Graph (`PDG`) class for representing uncertainty over graph structures
- `EdgeProbabilities` dataclass for edge state probability distributions
- Compact binary `PDG.compress()` / `PDG.decompress()` serialisation
- GraphML I/O support for PDG (`read_pdg`, `write_pdg`)
- Filter expression evaluation (`evaluate_filter`, `validate_filter`, `filter_entries`)
- Metadata-driven weight computation (`compute_weight`, `validate_weight_spec`)
- Safe expression evaluation using `simpleeval` library

## [0.4.0 Caching Infrastructure] - 2026-02-18

### Added
- Token-based caching infrastructure
- Compression and decompression support for JSON format
- Compression and decompression support for GraphML format

## [0.3.0 Bayesian Networks] - 2025-12-15

### Added
- Bayesian Network (`BN`) class
- Local probability distribution classes
- DSC file format support (read and write)
- XDSL file format support (read and write)

## [0.2.0 Graph classes] - 2025-11-30

### Added
- Simple Dependency Graphs (`SDG`)
- Partially Directed Acyclic Graphs (`PDAG` and `CPDAG`)
- Directed Acyclic Graphs (`DAG`)
- conversion between the different graph types
- read and write Tetrad and Bayesys format graph definition files


## [0.1.0 Foundation and utilities] - 2025-11-24

### Added
- Mathematical utilities for significant figures and logarithms
- Environment detection with intelligent caching
- Enhanced enumeration classes with metadata
- Timing and performance measurement tools
- Stable cross-platform random number generation
- Command-line interface and graph utilities
- Comprehensive API documentation
