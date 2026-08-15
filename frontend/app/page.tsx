export default function Home() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center px-6 py-24">
      <div className="flex w-full max-w-2xl flex-col items-center gap-4 text-center">
        <h1 className="text-4xl font-bold tracking-tight text-foreground sm:text-5xl">
          📝 YT Transcript Notes
        </h1>
        <p className="text-lg leading-8 text-zinc-600 dark:text-zinc-400 sm:text-xl sm:leading-9">
          Convert YouTube transcripts into clean, structured Markdown notes
          using AI.
        </p>
      </div>
    </main>
  );
}
