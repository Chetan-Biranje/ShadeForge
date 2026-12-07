import { useEffect, useRef } from "react";
import * as monaco from "monaco-editor/esm/vs/editor/editor.api.js";
import EditorWorker from "monaco-editor/esm/vs/editor/editor.worker.js?worker";
import "monaco-editor/esm/vs/basic-languages/python/python.contribution.js";
import "monaco-editor/esm/vs/basic-languages/rust/rust.contribution.js";
import "monaco-editor/esm/vs/basic-languages/typescript/typescript.contribution.js";
import "monaco-editor/esm/vs/basic-languages/javascript/javascript.contribution.js";
import "monaco-editor/esm/vs/basic-languages/markdown/markdown.contribution.js";
import "monaco-editor/esm/vs/basic-languages/shell/shell.contribution.js";

self.MonacoEnvironment = { getWorker: () => new EditorWorker() };

const languages: Record<string, string> = {
  py: "python", rs: "rust", ts: "typescript", tsx: "typescript",
  js: "javascript", jsx: "javascript", md: "markdown", sh: "shell",
};

export default function Editor({ path, contents }: { path: string; contents: string }) {
  const container = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!container.current) return;
    const extension = path.split(".").at(-1) ?? "";
    const model = monaco.editor.createModel(contents, languages[extension] ?? "plaintext");
    const editor = monaco.editor.create(container.current, {
      model,
      readOnly: true,
      domReadOnly: true,
      editContext: false,
      theme: "vs-dark",
      automaticLayout: true,
      ariaLabel: `${path}, read-only editor`,
      minimap: { enabled: false },
      fontSize: 13,
      lineHeight: 23,
      padding: { top: 16 },
      scrollBeyondLastLine: false,
    });
    return () => {
      editor.dispose();
      model.dispose();
    };
  }, [path, contents]);

  return <div className="editor" ref={container} />;
}
