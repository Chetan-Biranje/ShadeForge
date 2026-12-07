# Plugin development

The SDK and plugin manager are planned for v0.4. The extension contract will declare plugin identity, version, compatible SDK range, integrity digest, and requested capabilities. Installation requires a verified package and explicit permission review. Runtime API entry points will receive scoped handles for approved features and no ambient credentials or host process access.

Acceptance requires SDK conformance tests, an example extension, integrity validation, denied-capability tests, upgrade and uninstall tests, and documentation of the manifest and versioned API.
