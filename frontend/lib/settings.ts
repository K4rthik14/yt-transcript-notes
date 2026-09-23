/**
 * Settings constants for the note generation UI.
 *
 * These mirror the values and terminology supported by the FastAPI backend
 * (which in turn reuses src/utils/constant.py from the Streamlit app) and
 * the ranges enforced by the /api/notes/generate endpoint.
 */

export const GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.5-pro"] as const;

export const NOTE_STYLES = ["Study Notes", "Summary"] as const;

export const DEFAULT_MODEL = "gemini-2.5-flash";
export const DEFAULT_TEMPERATURE = 0.7;
export const DEFAULT_MAX_TOKENS = 4096;

export const TEMPERATURE_MIN = 0.0;
export const TEMPERATURE_MAX = 1.0;
export const TEMPERATURE_STEP = 0.05;

export const MAX_OUTPUT_TOKENS_MIN = 512;
export const MAX_OUTPUT_TOKENS_MAX = 8192;
export const MAX_OUTPUT_TOKENS_STEP = 256;

export const MIN_TRANSCRIPT_LENGTH = 50;
