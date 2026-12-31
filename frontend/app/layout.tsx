import type { Metadata } from "next";
import "@fontsource-variable/manrope";
import "@fontsource-variable/newsreader/wght-italic.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "TakeNote — YouTube to Notes",
  description:
    "Turn YouTube captions or a pasted transcript into study notes, a short summary, or flashcards. Copy or save as Markdown.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
