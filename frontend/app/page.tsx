"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import GeneratedOutput from "@/components/GeneratedOutput";
import SettingsPanel from "@/components/SettingsPanel";
import TranscriptInput from "@/components/TranscriptInput";

import { fetchYouTubeTranscript, generateNotes } from "@/lib/api";
import {
  DEFAULT_MAX_TOKENS,
  DEFAULT_MODEL,
  DEFAULT_TEMPERATURE,
  MIN_TRANSCRIPT_LENGTH,
} from "@/lib/settings";

export default function Home() {
  // Transcript input state
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [transcript, setTranscript] = useState("");

  // Generation settings (local state only, no persistence)
  const [noteStyle, setNoteStyle] = useState("Study Notes");
  const [modelName, setModelName] = useState<string>(DEFAULT_MODEL);
  const [temperature, setTemperature] = useState(DEFAULT_TEMPERATURE);
  const [maxOutputTokens, setMaxOutputTokens] = useState(DEFAULT_MAX_TOKENS);

  // Workflow state
  const [isFetching, setIsFetching] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [fetchSuccess, setFetchSuccess] = useState<string | null>(null);
  const [generateError, setGenerateError] = useState<string | null>(null);

  // Generated output state
  const [generatedMarkdown, setGeneratedMarkdown] = useState("");
  const outputRef = useRef<HTMLDivElement | null>(null);

  const busy = isFetching || isGenerating;

  const handleFetchTranscript = useCallback(async () => {
    setFetchError(null);
    setFetchSuccess(null);
    setGenerateError(null);

    if (!youtubeUrl.trim()) {
      setFetchError("Please enter a YouTube URL first.");
      return;
    }

    setIsFetching(true);
    try {
      const res = await fetchYouTubeTranscript(youtubeUrl.trim());
      setTranscript(res.transcript);
      setFetchSuccess("Transcript fetched successfully!");
    } catch (err) {
      setFetchError(
        err instanceof Error ? err.message : "Failed to fetch transcript.",
      );
    } finally {
      setIsFetching(false);
    }
  }, [youtubeUrl]);

  const handleGenerateNotes = useCallback(async () => {
    setGenerateError(null);

    const cleanTranscript = transcript.trim();
    if (!cleanTranscript) {
      setGenerateError("Please paste a transcript first.");
      return;
    }
    if (cleanTranscript.length < MIN_TRANSCRIPT_LENGTH) {
      setGenerateError(
        `Transcript is too short. Minimum requirement is ${MIN_TRANSCRIPT_LENGTH} characters ` +
          `(currently ${cleanTranscript.length} characters).`,
      );
      return;
    }

    setIsGenerating(true);
    try {
      const res = await generateNotes({
        transcript: cleanTranscript,
        note_style: noteStyle,
        model_name: modelName,
        temperature,
        max_output_tokens: maxOutputTokens,
      });
      setGeneratedMarkdown(res.markdown);
    } catch (err) {
      setGenerateError(
        err instanceof Error ? err.message : "Failed to generate notes.",
      );
    } finally {
      setIsGenerating(false);
    }
  }, [transcript, noteStyle, modelName, temperature, maxOutputTokens]);

  // Bring the generated output into view once it appears.
  useEffect(() => {
    if (generatedMarkdown) {
      outputRef.current?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    }
  }, [generatedMarkdown]);

  const handleClearTranscript = useCallback(() => {
    setTranscript("");
    setFetchError(null);
    setFetchSuccess(null);
  }, []);

  return (
    <div className="flex flex-1 flex-col">
      <header className="flex flex-col items-center px-6 pb-10 pt-14 text-center sm:pt-20">
        <h1 className="text-4xl font-bold tracking-tight text-foreground sm:text-5xl">
          📝 YT Transcript Notes
        </h1>
        <p className="mt-4 max-w-2xl text-lg leading-8 text-zinc-600 dark:text-zinc-400 sm:text-xl sm:leading-9">
          Convert YouTube transcripts into clean, structured Markdown notes
          using AI.
        </p>
      </header>

      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-6 pb-24">
        <TranscriptInput
          youtubeUrl={youtubeUrl}
          onYoutubeUrlChange={setYoutubeUrl}
          transcript={transcript}
          onTranscriptChange={setTranscript}
          onClearTranscript={handleClearTranscript}
          onFetchTranscript={handleFetchTranscript}
          onGenerateNotes={handleGenerateNotes}
          isFetching={isFetching}
          isGenerating={isGenerating}
          fetchError={fetchError}
          fetchSuccess={fetchSuccess}
          generateError={generateError}
        />

        <SettingsPanel
          noteStyle={noteStyle}
          onNoteStyleChange={setNoteStyle}
          modelName={modelName}
          onModelNameChange={setModelName}
          temperature={temperature}
          onTemperatureChange={setTemperature}
          maxOutputTokens={maxOutputTokens}
          onMaxOutputTokensChange={setMaxOutputTokens}
          disabled={busy}
        />

        <div ref={outputRef}>
          {generatedMarkdown && (
            <GeneratedOutput
              markdown={generatedMarkdown}
              onClear={() => setGeneratedMarkdown("")}
            />
          )}
        </div>
      </main>
    </div>
  );
}
