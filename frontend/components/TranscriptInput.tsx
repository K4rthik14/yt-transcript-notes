"use client";

import { useMemo } from "react";

import Alert from "@/components/Alert";

interface TranscriptInputProps {
  youtubeUrl: string;
  onYoutubeUrlChange: (value: string) => void;
  transcript: string;
  onTranscriptChange: (value: string) => void;
  onClearTranscript: () => void;
  onFetchTranscript: () => void;
  onGenerateNotes: () => void;
  isFetching: boolean;
  isGenerating: boolean;
  fetchError: string | null;
  fetchSuccess: string | null;
  generateError: string | null;
}

const labelClass =
  "mb-1.5 block text-sm font-medium text-zinc-700 dark:text-zinc-300";
const inputClass =
  "w-full rounded-lg border border-zinc-300 bg-white px-3.5 py-2.5 text-sm text-foreground placeholder:text-zinc-400 focus:border-zinc-500 focus:outline-none focus:ring-2 focus:ring-zinc-400/40 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-900";

export default function TranscriptInput({
  youtubeUrl,
  onYoutubeUrlChange,
  transcript,
  onTranscriptChange,
  onClearTranscript,
  onFetchTranscript,
  onGenerateNotes,
  isFetching,
  isGenerating,
  fetchError,
  fetchSuccess,
  generateError,
}: TranscriptInputProps) {
  // Same stats as the Streamlit app: raw character length and
  // whitespace-separated word count.
  const { charCount, wordCount } = useMemo(() => {
    return {
      charCount: transcript.length,
      wordCount:
        transcript.trim() === "" ? 0 : transcript.trim().split(/\s+/).length,
    };
  }, [transcript]);

  const busy = isFetching || isGenerating;

  return (
    <section className="rounded-xl border border-zinc-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 sm:p-6">
      <h2 className="mb-4 text-lg font-semibold tracking-tight text-foreground">
        📄 Transcript
      </h2>

      {/* YouTube URL input + Fetch button */}
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end">
        <label className="flex-1">
          <span className={labelClass}>YouTube URL (Optional)</span>
          <input
            type="url"
            value={youtubeUrl}
            onChange={(e) => onYoutubeUrlChange(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !busy) {
                onFetchTranscript();
              }
            }}
            placeholder="https://www.youtube.com/watch?v=..."
            disabled={busy}
            className={inputClass}
          />
        </label>
        <button
          type="button"
          onClick={onFetchTranscript}
          disabled={busy}
          className="flex h-[42px] items-center justify-center gap-2 self-start rounded-lg border border-zinc-300 px-4 text-sm font-medium text-foreground transition-colors hover:bg-zinc-100 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-700 dark:hover:bg-zinc-800 sm:self-auto"
        >
          {isFetching && (
            <span
              className="h-4 w-4 animate-spin rounded-full border-2 border-zinc-400 border-t-transparent"
              aria-hidden="true"
            />
          )}
          {isFetching ? "Fetching..." : "📥 Fetch Transcript"}
        </button>
      </div>

      {(fetchError || fetchSuccess) && (
        <div className="mb-4">
          {fetchError ? (
            <Alert tone="error">{fetchError}</Alert>
          ) : (
            <Alert tone="success">{fetchSuccess}</Alert>
          )}
        </div>
      )}

      {/* Transcript textarea */}
      <label className="mb-4 block">
        <span className={labelClass}>Paste your YouTube transcript</span>
        <textarea
          value={transcript}
          onChange={(e) => onTranscriptChange(e.target.value)}
          rows={12}
          placeholder="Paste the transcript here..."
          disabled={isGenerating}
          className={`${inputClass} resize-y font-mono leading-relaxed`}
        />
      </label>

      {/* Stats + actions */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-zinc-500 dark:text-zinc-400">
          📊 <span className="font-medium text-zinc-700 dark:text-zinc-300">Characters:</span>{" "}
          {charCount.toLocaleString()} |{" "}
          <span className="font-medium text-zinc-700 dark:text-zinc-300">Words:</span>{" "}
          {wordCount.toLocaleString()}
        </p>
        <div className="flex gap-3">
          <button
            type="button"
            onClick={onGenerateNotes}
            disabled={busy}
            className="flex flex-1 items-center justify-center gap-2 rounded-lg bg-foreground px-5 py-2.5 text-sm font-medium text-background transition-opacity hover:opacity-85 disabled:cursor-not-allowed disabled:opacity-50 sm:flex-none"
          >
            {isGenerating && (
              <span
                className="h-4 w-4 animate-spin rounded-full border-2 border-current opacity-60"
                aria-hidden="true"
              />
            )}
            {isGenerating ? "Generating..." : "✨ Generate Notes"}
          </button>
          <button
            type="button"
            onClick={onClearTranscript}
            disabled={busy || !transcript}
            className="rounded-lg border border-zinc-300 px-4 py-2.5 text-sm font-medium text-foreground transition-colors hover:bg-zinc-100 disabled:cursor-not-allowed disabled:opacity-40 dark:border-zinc-700 dark:hover:bg-zinc-800"
          >
            🗑️ Clear Transcript
          </button>
        </div>
      </div>

      {generateError && (
        <div className="mt-4">
          <Alert tone="error">{generateError}</Alert>
        </div>
      )}
    </section>
  );
}
