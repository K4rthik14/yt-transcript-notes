import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Copy, Download, X } from "lucide-react";
import { generateMarkdownFilename } from "@/lib/markdown";

export default function GeneratedOutput({
  markdown,
  onClear,
}: {
  markdown: string;
  onClear: () => void;
}) {
  const [raw, setRaw] = useState(false);
  const [copy, setCopy] = useState("Copy");
  async function copyNotes() {
    try {
      await navigator.clipboard.writeText(markdown);
      setCopy("Copied!");
    } catch {
      setRaw(true);
      setCopy("Select text to copy");
    }
    setTimeout(() => setCopy("Copy"), 2500);
  }

  return (
    <section className="card output">
      <div className="tools">
        <button onClick={() => setRaw(!raw)}>
          {raw ? "Preview" : "Markdown"}
        </button>
        <button onClick={copyNotes}>
          <Copy />
          {copy}
        </button>
        <a
          download={generateMarkdownFilename(markdown)}
          href={
            "data:text/markdown;charset=utf-8," + encodeURIComponent(markdown)
          }
        >
          <Download />
          Save .md
        </a>
        <button aria-label="Close notes" onClick={onClear}>
          <X />
        </button>
      </div>
      {raw ? (
        <pre>{markdown}</pre>
      ) : (
        <article>
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            skipHtml
            disallowedElements={["img"]}
          >
            {markdown.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, "")}
          </ReactMarkdown>
        </article>
      )}
    </section>
  );
}
