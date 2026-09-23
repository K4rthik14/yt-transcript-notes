/**
 * Client-side helpers for working with generated Markdown.
 */

/**
 * Derive a .md download filename from the first H1 title in the Markdown.
 * Falls back to "notes.md" when no usable title is present.
 */
export function generateMarkdownFilename(markdown: string): string {
  const match = markdown.match(/^#\s+(.+)$/m);
  const title = match ? match[1] : "";

  const slug = title
    .toLowerCase()
    .replace(/[^\w\s-]/g, "")
    .trim()
    .replace(/[\s-]+/g, "-");

  return slug ? `${slug}.md` : "notes.md";
}
