# Contributing

Read the [project brief](docs/BRIEF.md), [installation guide](docs/INSTALL.md) and [conventions](docs/CONVENTIONS.md) first. Follow the existing [code of conduct](CODE_OF_CONDUCT.md) when collaborating.

## Make a change

1. Search [issues](https://github.com/TolongLabs/Survivor3D/issues) and [pull requests](https://github.com/TolongLabs/Survivor3D/pulls), including closed items. Reuse or link overlapping work before opening a new issue.
2. Create a feature branch from an up-to-date `main`. Limit the diff to the agreed scope.
3. Run `bun run check` and record the result. For gameplay changes, test the affected experience interactively and distinguish that result from the headless tests.
4. Push your branch and open a pull request targeting `main`. Link the issue using `Closes #<number>` when the PR resolves it. Describe the change, tests and remaining limits.
5. Wait for required checks to pass. Maintainers can self-merge a reviewed PR using rebase merge. Synchronize local `main` after merge and remove the merged branch.

Use linear history. Never force-push, directly push changes to `main`, or bypass failing checks. Keep unrelated local changes intact. The opt-in local check hook is documented in [Install](docs/INSTALL.md).

## Attribution

Preserve the [MIT license](LICENSE), copyright, original contributor credit and resource attribution. New contributions should be compatible with the project license. Disclose relevant AI assistance and verify its output; do not add unlicensed assets or secrets.

For security issues, follow [Security](SECURITY.md) rather than opening a public issue.
