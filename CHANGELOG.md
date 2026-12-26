# Changelog

## [Unreleased]

- Shared project tool: `ctest` runs with `--no-tests=error`, so a test build that registers no test fails instead of passing.
- The changelog is no longer merged with `merge=union`, which left entries repeated or in the wrong section.
- CI: a push starts the workflows only on `main`, so a pull request is no longer checked twice.
- CodeQL workflow: newer pinned version of the CodeQL action.
- The project manifest and the texts of the README files (eight languages) describe what the repository does today in place of calling it a skeleton.
- README (eight languages): the quick facts give the number of automated tests. The list of repositories includes NEXUSWAVE-IOS.

## [0.0.1] - Hardware notes and checks

- README in eight languages brought up to date with what is on `main`, generated from NEXUSWAVE-DOCS.

- Fixed: an approved interface was accepted with empty text in a field or in its record, and a measurement with only spaces in a field; both count as not stated.
- Tests of every refusal of the design checks and of what the command prints.
- Design inputs: the candidate parts and the open points are listed in full; an item cannot appear twice.
- Lists of the external interfaces (`docs/interfaces.json`), the bench tests (`docs/bench_tests.json`) and the measurement records (`docs/measurements.json`), with checks: an approved interface has no unknown field and a bench result needs a written criterion and measured records, never simulated ones. Nothing has been measured.
- The project manifest states its level of evidence (`evidence`: `none`, nothing has been shown to work on a bench or in use) and whether the repository depends on hardware (`hardware_bound`: `true`).
- Repository skeleton: manifest, documentation in eight languages, shared checks and CI.
- Schematics, boards, reference data and analog MPX chain: first minimal structure with its tests.

### Changed

- The banner has the same composition as in the sister ecosystem: the emblem on the left, the name, the group and the technologies.
- The name and e-mail of the author are now in the file headers and in an author section of the README in the eight languages.
- The shared validator requires `evidence` and `hardware_bound` in the project manifest.
- The workflows use the newer pinned versions of the actions they call.
