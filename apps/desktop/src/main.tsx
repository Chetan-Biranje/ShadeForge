import { invoke, isTauri } from "@tauri-apps/api/core";
import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const Editor = lazy(() => import("./editor"));

type DirectoryEntry = { name: string; directory: boolean };
type Project = { name: string };
type DocumentView =
  | { status: "loading"; path: string }
  | { status: "error"; path: string; message: string }
  | { status: "ready"; path: string; contents: string };
type DirectoryView =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; entries: DirectoryEntry[] };

function message(error: unknown) {
  return typeof error === "string" ? error : "The workspace operation failed.";
}

function Directory({
  path, selected, select,
}: { path: string; selected?: string; select: (path: string) => void }) {
  const [state, setState] = useState<DirectoryView>({ status: "loading" });

  useEffect(() => {
    let current = true;
    invoke<DirectoryEntry[]>("list_directory", { path }).then(
      (entries) => { if (current) setState({ status: "ready", entries }); },
      (error: unknown) => { if (current) setState({ status: "error", message: message(error) }); },
    );
    return () => { current = false; };
  }, [path]);

  if (state.status === "loading") return <p className="tree-note" role="status">Loading folder…</p>;
  if (state.status === "error") return <p className="tree-note error" role="alert">{state.message}</p>;
  if (!state.entries.length) return <p className="tree-note">No visible files</p>;
  return <ul className="tree">
    {state.entries.map((entry) => {
      const entryPath = path ? `${path}/${entry.name}` : entry.name;
      return <li key={entryPath}>
        {entry.directory
          ? <Folder name={entry.name} path={entryPath} selected={selected} select={select} />
          : <button className="tree-row" title={entry.name}
              aria-current={selected === entryPath ? "true" : undefined}
              onClick={() => select(entryPath)}>
              <span className="tree-icon" aria-hidden="true">▤</span><span>{entry.name}</span>
            </button>}
      </li>;
    })}
  </ul>;
}

function Folder({
  path, name, selected, select,
}: { path: string; name: string; selected?: string; select: (path: string) => void }) {
  const [expanded, setExpanded] = useState(false);
  return <>
    <button className="tree-row" aria-expanded={expanded} title={name}
      onClick={() => setExpanded((open) => !open)}>
      <span className="tree-icon" aria-hidden="true">{expanded ? "⌄" : "›"}</span>
      <span>{name}</span>
    </button>
    {expanded && <Directory path={path} selected={selected} select={select} />}
  </>;
}

function Empty({ title, detail }: { title: string; detail: string }) {
  return <section className="empty">
    <div className="empty-mark" aria-hidden="true">⌘</div>
    <h1>{title}</h1><p>{detail}</p>
  </section>;
}

function Workspace({ project }: { project: Project }) {
  const [document, setDocument] = useState<DocumentView>();
  const sequence = useRef(0);

  async function select(path: string) {
    const request = ++sequence.current;
    setDocument({ status: "loading", path });
    try {
      const contents = await invoke<string>("read_file", { path });
      if (request === sequence.current) setDocument({ status: "ready", path, contents });
    } catch (error) {
      if (request === sequence.current) setDocument({ status: "error", path, message: message(error) });
    }
  }

  return <div className="workspace">
    <aside className="explorer" aria-label="Project files">
      <h2>Explorer</h2>
      <p className="project-name" title={project.name}>{project.name}</p>
      <Directory path="" selected={document?.path} select={select} />
    </aside>
    <main className="work-area">
      {document && <div className="file-bar"><span>{document.path}</span><span>Read-only</span></div>}
      {!document && <Empty title="Select a file" detail="Open a text file from the explorer to preview it." />}
      {document?.status === "loading" && <p className="notice" role="status">Opening file…</p>}
      {document?.status === "error" && <p className="notice error" role="alert">{document.message}</p>}
      {document?.status === "ready" && <Suspense fallback={<p className="notice" role="status">Loading editor…</p>}>
        <Editor path={document.path} contents={document.contents} />
      </Suspense>}
    </main>
  </div>;
}

function App() {
  const native = isTauri();
  const [project, setProject] = useState<(Project & { revision: number })>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function open() {
    setBusy(true);
    setError("");
    try {
      const selected = await invoke<Project | null>("open_project");
      if (selected) setProject((previous) => ({ ...selected, revision: (previous?.revision ?? 0) + 1 }));
    } catch (error) {
      setError(message(error));
    } finally {
      setBusy(false);
    }
  }

  return <div className="app">
    <header className="topbar">
      <div className="brand"><span className="brand-mark" aria-hidden="true">⌁</span> ShadeForge</div>
      <span className="workspace-label">Developer Workspace</span>
      <button className="open-button" disabled={!native || busy} onClick={open}>
        {busy ? "Selecting folder…" : "Open Project"}
      </button>
    </header>
    {error && <p className="notice error" role="alert">{error}</p>}
    {project ? <Workspace key={project.revision} project={project} /> : <main className="initial">
      <Empty title={native ? "Open a local project" : "Desktop runtime required"}
        detail={native ? "Choose a folder to browse and preview its source files."
          : "Launch ShadeForge through Tauri to access the native folder picker."} />
    </main>}
    <footer className="statusbar"><span>Local workspace</span><span>Read-only</span></footer>
  </div>;
}

createRoot(document.getElementById("root")!).render(<App />);
