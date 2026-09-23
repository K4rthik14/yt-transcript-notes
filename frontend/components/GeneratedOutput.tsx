"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import type { Components } from "react-markdown";

import { generateMarkdownFilename } from "@/lib/markdown";

interface GeneratedOutputProps {
  markdown: string;
  onClear: () => void;
}

type ViewMode = "preview" | "raw";

// Tailwind classes for each Markdown element rendered in the preview.
const markdownStyles: Components = {
  h1: ({ children }) => (
    <h1 className="mb-4 mt-2 text-2xl font-bold tracking-tight first:mt-0">
      {children}
    </h1>
  ),
  h2: ({ children }) => (
    <h2 className="mb-3 mt-6 text-xl font-semibold tracking-tight">{children}</h2>
  ),
  h3: ({ children }) => (
    <h3 className="mb-2 mt-5 text-lg font-semibold">{children}</h3>
  ),
  h4: ({ children }) => (
    <h4 className="mb-2 mt-4 font-semibold">{children}</h4>
  ),
  h5: ({ children }) => (
    <h5 className="mb-2 mt-4 font-semibold">{children}</h5>
  ),
  h6: ({ children }) => (
    <h6 className="mb-2 mt-4 font-semibold">{children}</h6>
  ),
  p: ({ children }) => <p className="mb-4 leading-7">{children}</p>,
  ul: ({ children }) => (
    <ul className="mb-4 list-disc space-y-1 pl-6">{children}</ul>
  ),
  ol: ({ children }) => (
    <ol className="mb-4 list-decimal space-y-1 pl-6">{children}</ol>
  ),
  li: ({ children }) => <li className="leading-7">{children}</li>,
  strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
  em: ({ children }) => <em className="italic">{children}</em>,
  a: ({ children, href }) => (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="text-blue-600 underline dark:text-blue-400"
    >
      {children}
    </a>
  ),
  blockquote: ({ children }) => (
    <blockquote className="mb-4 border-l-4 border-zinc-300 pl-4 italic text-zinc-600 dark:border-zinc-700 dark:text-zinc-400">
      {children}
    </blockquote>
  ),
  hr: () => <hr className="my-6 border-zinc-200 dark:border-zinc-800" />,
  pre: ({ children }) => (
    <pre className="mb-4 overflow-x-auto rounded-lg bg-zinc-950 p-4 font-mono text-sm leading-6 text-zinc-100 [&_code]:bg-transparent [&_code]:p-0 [&_code]:text-inherit">
      {children}
    </pre>
  ),
  code: ({ children }) => (
    <code className="rounded bg-zinc-100 px-1.5 py-0.5 font-mono text-[0.85em] dark:bg-zinc-800">
      {children}
    </code>
  ),
};

export default function GeneratedOutput({
  markdown,
  onClear,
}: GeneratedOutputProps) {
  const [viewMode, setViewMode] = useState<ViewMode>("preview");
  const [copied, setCopied] = useState(false);
  const [copyError, setCopyError] = useState<string | null>(null);

  const handleCopy = async () => {
    setCopyError(null);
    try {
      await navigator.clipboard.writeText(markdown);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopyError(
        "Failed to copy. Your browser may not allow clipboard access.",
      );
    }
  };

  const handleDownload = () => {
    const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = generateMarkdownFilename(markdown);
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  const tabClass = (active: boolean) =>
    `flex-1 rounded-md px-4 py-1.5 text-sm font-medium transition-colors ${
      active
        ? "bg-foreground text-background"
        : "text-zinc-600 hover:text-foreground dark:text-zinc-400"
    }`;

  return (
    <section className="rounded-xl border border-zinc-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 sm:p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold tracking-tight text-foreground">
          📝 Generated Notes
        </h2>
        <button
          type="button"
          onClick={onClear}
          className="rounded-lg border border-zinc-300 px-3 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-zinc-100 dark:border-zinc-700 dark:hover:bg-zinc-800"
        >
          🗑️ Clear Generated Notes
        </button>
      </div>

      <div className="mb-4 flex rounded-lg border border-zinc-200 p-1 dark:border-zinc-800">
        <button
          type="button"
          onClick={() => setViewMode("preview")}
          className={tabClass(viewMode === "preview")}
        >
          Preview
        </button>
        <button
          type="button"
          onClick={() => setViewMode("raw")}
          className={tabClass(viewMode === "raw")}
        >
          Raw Markdown
        </button>
      </div>

      <div className="rounded-lg border border-zinc-200 bg-zinc-50 px-4 py-3 text-sm leading-relaxed text-foreground dark:border-zinc-800 dark:bg-zinc-950/50">
        {viewMode === "preview" ? (
          <ReactMarkdown components={markdownStyles}>{markdown}</ReactMarkdown>
        ) : (
          <pre className="overflow-x-auto whitespace-pre-wrap font-mono text-[0.85em] leading-6">
            {markdown}
          </pre>
        )}
      </div>

      {copyError && (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 dark:border-red-900/60 dark:bg-red-950/40 dark:text-red-300">
          ⚠️ {copyError}
        </p>
      )}

      <div className="mt-4 flex flex-col gap-3 sm:flex-row">
        <button
          type="button"
          onClick={handleCopy}
          className="rounded-lg bg-foreground px-5 py-2.5 text-sm font-medium text-background transition-opacity hover:opacity-85"
        >
          {copied ? "✓ Copied!" : "📋 Copy Markdown"}
        </button>
        <button
          type="button"
          onClick={handleDownload}
          className="rounded-lg border border-zinc-300 px-5 py-2.5 text-sm font-medium text-foreground transition-colors hover:bg-zinc-100 dark:border-zinc-700 dark:hover:bg-zinc-800"
        >
          ⬇️ Download Markdown
        </button>
      </div>
    </section>
  );
}
