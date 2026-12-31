// Rank sentences by recurring content words, then restore transcript order.
const filler = new Set(
  "this that they them their these those with from your have will would about when what there then into just which some were also than like more make very going been here really because should could after before".split(
    " ",
  ),
);
function words(line: string) {
  return [
    ...new Set(
      (line.toLowerCase().match(/[\p{L}\p{N}]{4,}/gu) || []).filter(
        (word) => !filler.has(word),
      ),
    ),
  ];
}

export function extract(text: string, style: string) {
  const clean = text
    .replace(/^\s*\[?(?:\d+:)?\d{1,2}:\d{2}\]?\s*/gm, "")
    .replace(/\[(?:music|applause|laughter)\]/gi, "")
    .trim();
  const lines = [
    ...new Set(
      clean
        .split(/(?<=[.!?。！？])\s+|\n{2,}/)
        .flatMap(
          (s) =>
            s
              .replace(/\s+/g, " ")
              .trim()
              .match(/.{1,260}(?:\s|$)|\S{261,}/gu) || [],
        )
        .map((s) => s.trim())
        .filter(Boolean),
    ),
  ];
  if (!lines.length) throw new Error("Please include some spoken text.");
  const counts = new Map<string, number>();
  const rows = lines.map((line, index) => {
    const terms = words(line);
    for (const word of terms) counts.set(word, (counts.get(word) || 0) + 1);
    return { line, index, terms };
  });
  const ranked = rows
    .map((row) => ({
      ...row,
      score:
        row.terms.reduce((n, w) => n + Math.log(1 + counts.get(w)!), 0) /
          Math.sqrt(row.terms.length || 1) +
        (row.index === 0 ? 2 : 0),
    }))
    .sort((a, b) => b.score - a.score);
  const select = (n: number) =>
    ranked.slice(0, n).sort((a, b) => a.index - b.index);
  const escape = (s: string) => s.replace(/[\\*_[\]#<>~`|]/g, "\\$&");
  if (style === "Summary") {
    return (
      "# Summary\n\n" +
      select(Math.min(4, Math.ceil(rows.length / 3)))
        .map((r) => escape(r.line))
        .join(" ")
    );
  }
  if (style === "Flashcards") {
    const used = new Set<string>();
    const cards = select(10).flatMap(({ line, terms }) => {
      const word = terms
        .sort((a, b) => counts.get(b)! - counts.get(a)!)
        .find((w) => !used.has(w));
      if (!word) return [];
      used.add(word);
      const pattern = new RegExp(
        "(?<![\\p{L}\\p{N}])" + word + "(?![\\p{L}\\p{N}])",
        "giu",
      );
      const answer = line.match(pattern)?.[0];
      if (!answer) return [];
      return [
        "**Fill in the blank**\n\n" +
          escape(line.replace(pattern, "[…]")) +
          "\n\n**Answer** — " +
          answer,
      ];
    });
    if (!cards.length)
      throw new Error("Try study notes or a longer transcript for flashcards.");
    return "# Flashcards\n\n" + cards.join("\n\n---\n\n");
  }
  const topics = [...counts]
    .filter(([, n]) => n > 1)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6)
    .map(([w]) => w);
  const highlights = select(Math.min(12, Math.ceil(rows.length * 0.6))).map(
    (r) => "- " + escape(r.line),
  );
  return (
    "# Study notes\n\n## Key points\n\n" +
    highlights.join("\n") +
    (topics.length ? "\n\n## Terms to review\n\n" + topics.join(" · ") : "")
  );
}
