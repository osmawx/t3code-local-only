# T3 Army

Independent macOS Apple Silicon edition derived from `osmawx/t3code`. Releases use the pinned T3 Code 0.1.18 bundle and the T3 Osmaw 1.1.0 changes. The original bundle identifier, profile and DMG asset naming are retained for upgrades from Local Only 0.1.0. This is not an InfoSec approval or an OS sandbox: local shell commands and configured providers still have their usual access.

- Separately installed app and profile (`~/.t3-local-only`); the normal fork is not modified.
- Desktop-only bootstrap and loopback listener. T3 Connect, peer links, guest links, device pairing and remote device control, built-in SSH and Tailscale Serve are unavailable. Local terminal, previews and providers remain. The preview **tunnel** is disabled; the built-in local browser is not.
- Checks this repository's stable GitHub Releases for updates. The app verifies the DMG digest and the signed app's identifier and version before offering a restart. Releases are ad hoc signed, not notarized. No upstream or main-fork DMGs are accepted.

Use [GitHub Releases](https://github.com/osmawx/t3code-local-only/releases) for installation. For a new release, dispatch the `Release T3 Army for macOS` workflow on `local-only` with a strictly higher version. The workflow checks the pinned upstream checksum, builds the app, runs tests and publishes the edition-specific DMG.
