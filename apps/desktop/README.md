# ShadeForge Desktop

The first v0.2 slice opens a local project folder, browses its subdirectories, and previews UTF-8 text in a read-only Monaco editor. Previewed source stays on the machine. The frontend bundles Monaco and does not need a CDN.

Install Node.js 22.12+ or Node.js 20.19+, stable Rust and [Tauri 2 platform prerequisites](https://v2.tauri.app/start/prerequisites/). From this directory run:

```sh
npm ci
npm run tauri dev
```

Choose **Open Project**, select a local folder, then choose a file in Explorer. The native process keeps access scoped to the selected folder. The explorer omits dotfiles, some credential filenames and generated folders, and skips symbolic links. Previews support UTF-8 text up to 1 MiB. Individual directory listings are capped at 2,000 visible entries. The desktop explorer does not apply `.gitignore` rules in this milestone.

Build the frontend with `npm run build`. Run Rust tests with `cargo test --locked --manifest-path src-tauri/Cargo.toml` on a machine with the platform dependencies. A browser launch without Tauri shows the runtime requirement. Git status and diffs, approved saves and the terminal follow in later v0.2 slices.
