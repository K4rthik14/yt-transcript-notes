"use client";

import { useRef, useState } from "react";
import {
  BookOpen,
  Check,
  CircleHelp,
  Clipboard,
  FileText,
  Layers,
  Link2,
  LoaderCircle,
  NotebookPen,
  Play,
  Sparkles,
  TextAlignStart,
  X,
} from "lucide-react";
import GeneratedOutput from "@/components/GeneratedOutput";
import { ApiError, fetchYouTubeTranscript, generateNotes } from "@/lib/api";
import { extract } from "@/lib/extract";
import {
  MAX_TRANSCRIPT_LENGTH,
  MIN_TRANSCRIPT_LENGTH,
  sample,
} from "@/lib/settings";

const formats = [
  { name: "Study Notes", icon: BookOpen, detail: "Key ideas & terms" },
  { name: "Summary", icon: TextAlignStart, detail: "A quick overview" },
  { name: "Flashcards", icon: Layers, detail: "Practice recall" },
];

export default function Home() {
  const [paste, setPaste] = useState(false);
  const [link, setLink] = useState("");
  const [transcript, setTranscript] = useState("");
  const [style, setStyle] = useState("Study Notes");
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [markdown, setMarkdown] = useState("");
  const help = useRef<HTMLDialogElement>(null);
  const result = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const busy = Boolean(status);
  function reset() {
    setError("");
    setNotice("");
    setMarkdown("");
  }
  async function readLink() {
    try {
      setLink((await navigator.clipboard.readText()).trim());
      reset();
    } catch {
      setError("Paste the link directly into the field.");
    }
    input.current?.focus();
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    reset();
    try {
      let text = transcript.trim();
      if (!paste) {
        if (!link.trim()) throw new Error("Enter a YouTube video link first.");
        setStatus("Getting captions…");
        text = (await fetchYouTubeTranscript(link.trim())).transcript.trim();
        setTranscript(text);
      }
      if (text.length < MIN_TRANSCRIPT_LENGTH)
        throw new Error("Use at least 50 characters of spoken text.");
      if (text.length > MAX_TRANSCRIPT_LENGTH)
        throw new Error("Paste a shorter section of up to 100,000 characters.");
      setStatus("Making notes…");
      try {
        if (text.length > 30000 || text === sample) throw new ApiError("", 501);
        const response = await generateNotes({
          transcript: text,
          note_style: style,
        });
        setMarkdown(response.markdown);
      } catch (err) {
        const code = err instanceof ApiError ? err.status : 0;
        setNotice(
          (code === 429
            ? "AI limit reached. Try again tomorrow. "
            : code === 501
              ? ""
              : "AI is unavailable. ") +
            "These notes use excerpts from the transcript.",
        );
        setMarkdown(extract(text, style));
      }
      requestAnimationFrame(() =>
        result.current?.scrollIntoView({ behavior: "smooth", block: "start" }),
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong. Try again.",
      );
    } finally {
      setStatus("");
    }
  }

  return (
    <>
      <header>
        <div className="brand">
          <span>
            <NotebookPen />
          </span>
          TakeNote
        </div>
        <nav>
          <button onClick={() => help.current?.showModal()}>
            <CircleHelp />
            How it works
          </button>
          <a
            aria-label="GitHub repository"
            href="https://github.com/K4rthik14/yt-transcript-notes"
            target="_blank"
            rel="noreferrer"
          >
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M12 .6a11.7 11.7 0 0 0-3.7 22.8c.6.1.8-.25.8-.56v-2.2c-3.3.7-4-1.4-4-1.4-.54-1.37-1.32-1.74-1.32-1.74-1.08-.73.08-.72.08-.72 1.2.09 1.83 1.23 1.83 1.23 1.06 1.83 2.8 1.3 3.48 1 .1-.77.41-1.3.75-1.59-2.63-.3-5.38-1.31-5.38-5.83 0-1.29.45-2.34 1.21-3.16-.12-.3-.52-1.5.12-3.12 0 0 1-.32 3.25 1.2a11.29 11.29 0 0 1 5.92 0c2.25-1.52 3.25-1.2 3.25-1.2.64 1.62.24 2.82.12 3.12.76.82 1.21 1.87 1.21 3.16 0 4.53-2.76 5.52-5.4 5.82.43.37.8 1.09.8 2.2v3.23c0 .31.22.67.82.56A11.7 11.7 0 0 0 12 .6Z" />
            </svg>
            GitHub
          </a>
        </nav>
      </header>
      <main>
        <div className="intro">
          <h1>
            Turn YouTube into{" "}
            <em>
              notes.
              <svg viewBox="0 0 160 14" aria-hidden="true">
                <path
                  d="M3 11Q67 -2 157 6Q65 4 14 13"
                  fill="currentColor"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                />
              </svg>
            </em>
          </h1>
          <p>
            Paste a video link or transcript. Get study notes, a summary, or
            flashcards.
          </p>
        </div>
        <form className="card" onSubmit={submit}>
          <fieldset disabled={busy}>
            <div className="tabs">
              <button
                type="button"
                aria-pressed={!paste}
                onClick={() => {
                  reset();
                  setPaste(false);
                }}
              >
                <span className="youtube">
                  <Play />
                </span>
                YouTube link
              </button>
              <button
                type="button"
                aria-pressed={paste}
                onClick={() => {
                  reset();
                  setPaste(true);
                }}
              >
                <FileText />
                Paste transcript
              </button>
            </div>
            {paste ? (
              <div className="paste">
                <textarea
                  aria-label="Transcript"
                  placeholder="Paste your transcript here…"
                  value={transcript}
                  onChange={(e) => {
                    reset();
                    setTranscript(e.target.value);
                  }}
                />
                <div>
                  <span>
                    {transcript.trim().length.toLocaleString()} characters
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      reset();
                      setTranscript("");
                    }}
                  >
                    Clear
                  </button>
                </div>
              </div>
            ) : (
              <div className="url">
                <Link2 />
                <input
                  ref={input}
                  aria-label="YouTube link"
                  inputMode="url"
                  placeholder="https://www.youtube.com/watch?v=…"
                  value={link}
                  onChange={(e) => {
                    reset();
                    setLink(e.target.value);
                  }}
                />
                <button type="button" onClick={readLink}>
                  <Clipboard />
                  Paste
                </button>
              </div>
            )}
            {error && (
              <p className="error" role="alert">
                {error}{" "}
                {!paste && (
                  <button
                    type="button"
                    onClick={() => {
                      reset();
                      setPaste(true);
                    }}
                  >
                    Paste transcript
                  </button>
                )}
              </p>
            )}
            <h2>Choose a format</h2>
            <div className="formats">
              {formats.map(({ name, icon: Icon, detail }) => (
                <button
                  key={name}
                  type="button"
                  aria-pressed={name === style}
                  onClick={() => {
                    reset();
                    setStyle(name);
                  }}
                >
                  <span className="badge">
                    <Icon />
                  </span>
                  <span className="radio">{name === style && <Check />}</span>
                  {name}
                  <small>{detail}</small>
                </button>
              ))}
            </div>
            <button className="generate" type="submit">
              {busy ? <LoaderCircle className="spin" /> : <Sparkles />}
              {status || "Generate notes"}
            </button>
          </fieldset>
        </form>
        <div ref={result} className="result" aria-live="polite">
          {markdown ? (
            <>
              {notice && <p className="notice">{notice}</p>}
              <GeneratedOutput markdown={markdown} onClear={reset} />
            </>
          ) : (
            <p className="sample">
              No video handy?{" "}
              <button
                disabled={busy}
                onClick={() => {
                  reset();
                  setPaste(true);
                  setTranscript(sample);
                }}
              >
                Try a sample transcript
              </button>
            </p>
          )}
        </div>
      </main>
      <dialog ref={help} aria-label="How it works">
        <button aria-label="Close" onClick={() => help.current?.close()}>
          <X />
        </button>
        <h2>How it works</h2>
        <p>
          Use a public YouTube video with captions. If captions are blocked,
          open the video description, select “Show transcript” and paste the
          text here.
        </p>
        <p>
          Pick a format and generate your notes. Copy the result or save it as a
          Markdown file.
        </p>
        <p>
          When AI is configured, transcripts may be sent to the model provider.
          Otherwise, your browser picks key sentences and creates recall
          exercises. Avoid sharing private information.
        </p>
      </dialog>
    </>
  );
}
