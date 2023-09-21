# Contributing to Glass Workbench

## Getting Started
- Clone the project locally
- Setup your public key if using SSH based authentication when interacting
  with Git from the CLI

## Making Changes
Nothing formal yet but we can try the following to start with:
- Create a GitLab Issue to define the work item, for team visibility
- Develop and test on a development branch linked to the GitLab Issue
- Submit code to remote regularly
- Unit tests are great but may take a toll on agility - call it the way you see it

## Submitting Changes
- Master branch IS the product - don't break it
- Add Bash script header when applicable: `#!/user/bin/env python3`
- Add documentation comments for all classes/functions
- Check if a module itself needs to be run/tested in Python shell and provide
  convenience class/static method
- Link the above through to a [`CHANGELOG.md`](CHANGELOG.md) update before
  merging to `master` branch
- Get MR reviewed as we start collaborating on this project and merge to `master` branch

## Code annotations
We use the following comment prefixes to align with Pycharm's 'TODO' annotation system
- FEATURE: Something that is user facing that adds value that we intend to deliver
- FUTURE: Capture an idea that could turn into a feature
- FIXME: A bug or important code-revision needing priority
- HACK: A fudge, may be covering a bug, or preventing full functionality or temp test code
- TODO: Minor feature or tech debt

## Architectural Guidelines
- Follow the Single Responsibility Principle
- Regularly review code for structure and technical debt
- Call it what it IS (see comments below)
- Follow the Model-View-Controller pattern 
- Understand SOLID; callbacks and delegates are your friends
- Refactor before we're swamped with TODOs
- Code Comments: Don't neglect them, esp class/method docstrings - they set expectations
- Think about corner cases - is the empty return case: [] or None?

## Open Questions
- [] What should the minimum tests be for a release to master?

## Current Contributors
- Richard Wakelin
- Christos Michaelides
