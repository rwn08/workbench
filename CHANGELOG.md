# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
- Added: Mock device - IP `0.0.0.0` returns captured responses from `mocks/` (see README); `mock_capture.py` records them
- Link to source in HTML output
- Minimal demo - create scripts
- Log downloads
- Log parsing
- Image uploads
- Option to “unify” date format on merged logs
- Bring in-source comments up to spec
- Expand epoch times in lines with "time" or UTC e.g. 1666240801
- File: Events
- File: Const State
- File: Dynamic State

## [0.0.2] - 2023-09-21

### Added

- This file. Previous changes can be tracked with `git log`, hence the arbitrarily
  chosen "initial" minor patch version (0.0.2) here to signify that this repository
  does not contain new code, but also it does not have a major or minor relase yet
- A few other minor informational updates to README.md and associated standardised
  project information files.
- A `requirements.txt` for quicker environment setup and maintenance

### Fixed

- No fixes in this release

### Changed

- No functional changes in this release
- `logtools` folder to `src` as per general convention for smaller projects
- A test file from the root project folder to a `tests` folder inside `src`

### Removed

- Some initial preferences about code reviews as we're moving to working on this
  code base all together.
