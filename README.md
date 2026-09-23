# YT Transcript Notes

> Convert YouTube transcripts into clean, structured, Obsidian-ready Markdown notes using AI.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![Markdown](https://img.shields.io/badge/Output-Markdown-success)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Overview

Long YouTube videos often contain valuable knowledge, but reviewing lengthy transcripts is time-consuming.

**YT Transcript Notes** transforms raw transcripts into structured, AI-generated Markdown notes that are easy to read, revise, and save inside tools like Obsidian.

Whether you're studying from tutorials, technical talks, lectures, or podcasts, this tool helps you convert hours of content into concise, organized notes in seconds.

---

## Features

- Paste transcript, fetch from YouTube URL, or upload `.txt` / `.md` / `.srt` / `.vtt`
- Generate AI-powered notes (streaming + auto-chunking for long videos)
- 6 note styles: Study, Summary, Cheat Sheet, Atomic, Flashcards, Mindmap
- Custom prompt templates: drop any `*.md` with `{{transcript}}` into `src/prompts/`
- Obsidian-ready Markdown (YAML frontmatter, `[[links]]`, Mermaid)
- History + auto-save to `output/` + copy box
- Download as `.md`

---

## Custom Templates

Add a file like `src/prompts/my_style.md` containing `{{transcript}}`.
It appears automatically in the Note Style dropdown as `My Style`.

---

## Planned Features

### Version 1.1

- Auto title generation
- YAML Frontmatter
- Tags
- Key Takeaways
- Definitions
- Action Items

### Version 1.2

- [x] Flashcards
- [x] Mermaid Mind Maps
- [x] Obsidian Internal Links (Atomic Notes)
- [x] Custom Prompt Templates

### Version 2

- [x] YouTube URL support
- [x] Upload transcript files
- PDF support
- Podcast transcripts
- Batch processing
- Ollama / Local LLM support

---

# Demo Workflow

```
Paste Transcript
        │
        ▼
Select Note Style
        │
        ▼
Choose AI Model
        │
        ▼
Generate Notes
        │
        ▼
Markdown Output
        │
        ▼
Download .md
```

---

# Example Output

```md
# Transformers Explained

## Summary

Transformers process sequences using self-attention rather than recurrence.

---

## Key Concepts

- Self Attention
- Positional Encoding
- Multi Head Attention
- Feed Forward Networks

---

## Definitions

### Self Attention

Allows every token to attend to every other token.

---

## Key Takeaways

- Parallel processing
- Better long-range context
- Foundation of modern LLMs

---

## Action Items

- Read Attention Is All You Need
- Implement Self Attention
```

---

# Project Structure

```
yt-transcript-notes/
│
├── app.py                  # Streamlit entry point
├── src/
│   ├── llm/                # Gemini client + note generator
│   ├── prompts/            # study.md, summary.md
│   ├── services/           # youtube, prompt_loader, file_export
│   ├── ui/                 # sidebar, transcript_input, output, download
│   └── utils/              # constants, helpers
├── tests/                  # pytest suite
├── output/                 # saved notes (gitignored)
├── requirements.txt
├── pyproject.toml          # pytest + ruff config
└── .env.example
```

---

# Tech Stack

- Python 3.11+
- Streamlit
- Gemini via `google-genai` SDK (v1+)
- `youtube-transcript-api` v1+ for URL fetching
- Markdown + Obsidian

---

# Note Styles

## Study Notes

Well-structured notes for revision.

---

## Summary

High-level overview.

---

## Cheat Sheet

Compact quick-reference tables and gotchas.

---

## Atomic Notes

Small reusable `[[linked]]` knowledge chunks for Obsidian.

---

## Flashcards

Q&A cards + key terms + quick quiz for active recall.

---

## Mindmap

Mermaid mindmap + branch notes for visual structure.

---

# Why This Project?

Most AI note-taking tools generate generic summaries.

This project focuses on a specific workflow:

> **YouTube Transcript → Structured Markdown Notes**

Designed for:

- Students
- AI Engineers
- Software Developers
- Self-learners
- Researchers

The generated notes are immediately usable inside Obsidian or any Markdown editor.

---

# Roadmap

## Done

- [x] Paste transcript + YouTube URL fetching + file upload (txt/md/srt/vtt)
- [x] 6 note styles (Study, Summary, Cheat Sheet, Atomic, Flashcards, Mindmap)
- [x] Custom prompt templates via auto-discovered `src/prompts/*.md`
- [x] Markdown generation (streaming + chunked merge for long videos)
- [x] Obsidian YAML frontmatter (title/source/style/model/date/tags)
- [x] Download Markdown + auto-save to `output/` + history + copy box
- [x] Token estimate + multi-chunk warning

## Next

- [ ] PDF support

## Future

---

# Future Ideas

- Knowledge Graph generation
- Timeline extraction
- Concept dependency maps
- Quiz generation
- Interview questions
- Semantic search
- Notion export
- PDF export
- Daily learning summaries

---

# Installation

```bash
git clone https://github.com/<username>/yt-transcript-notes.git

cd yt-transcript-notes

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and set GEMINI_API_KEY

streamlit run app.py
```

> The app renders even without an API key. Generation requires
> `GEMINI_API_KEY` in `.env` or Streamlit secrets.

---


---

# Inspiration

Built for learners who spend hours watching technical YouTube videos and want high-quality, AI-generated Markdown notes without manual formatting.

---

## Star the Repository ⭐

If this project helps you learn faster, consider giving it a ⭐ to support future development.