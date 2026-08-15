"use client";

import {
  GEMINI_MODELS,
  MAX_OUTPUT_TOKENS_MAX,
  MAX_OUTPUT_TOKENS_MIN,
  MAX_OUTPUT_TOKENS_STEP,
  NOTE_STYLES,
  TEMPERATURE_MAX,
  TEMPERATURE_MIN,
  TEMPERATURE_STEP,
} from "@/lib/settings";

interface SettingsPanelProps {
  noteStyle: string;
  onNoteStyleChange: (value: string) => void;
  modelName: string;
  onModelNameChange: (value: string) => void;
  temperature: number;
  onTemperatureChange: (value: number) => void;
  maxOutputTokens: number;
  onMaxOutputTokensChange: (value: number) => void;
  disabled: boolean;
}

const labelClass =
  "mb-1.5 block text-sm font-medium text-zinc-700 dark:text-zinc-300";
const selectClass =
  "w-full rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-foreground focus:border-zinc-500 focus:outline-none focus:ring-2 focus:ring-zinc-400/40 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-900";
const sliderClass =
  "w-full accent-zinc-900 disabled:cursor-not-allowed disabled:opacity-50 dark:accent-zinc-100";

export default function SettingsPanel({
  noteStyle,
  onNoteStyleChange,
  modelName,
  onModelNameChange,
  temperature,
  onTemperatureChange,
  maxOutputTokens,
  onMaxOutputTokensChange,
  disabled,
}: SettingsPanelProps) {
  return (
    <section className="rounded-xl border border-zinc-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 sm:p-6">
      <h2 className="mb-4 text-lg font-semibold tracking-tight text-foreground">
        ⚙️ Settings
      </h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <label>
          <span className={labelClass}>Note Style</span>
          <select
            value={noteStyle}
            onChange={(e) => onNoteStyleChange(e.target.value)}
            disabled={disabled}
            className={selectClass}
          >
            {NOTE_STYLES.map((style) => (
              <option key={style} value={style}>
                {style}
              </option>
            ))}
          </select>
        </label>

        <label>
          <span className={labelClass}>Gemini Model</span>
          <select
            value={modelName}
            onChange={(e) => onModelNameChange(e.target.value)}
            disabled={disabled}
            className={selectClass}
          >
            {GEMINI_MODELS.map((model) => (
              <option key={model} value={model}>
                {model}
              </option>
            ))}
          </select>
        </label>

        <label>
          <span className={labelClass}>
            Temperature — {temperature.toFixed(2)}
          </span>
          <input
            type="range"
            min={TEMPERATURE_MIN}
            max={TEMPERATURE_MAX}
            step={TEMPERATURE_STEP}
            value={temperature}
            onChange={(e) => onTemperatureChange(Number(e.target.value))}
            disabled={disabled}
            className={sliderClass}
          />
        </label>

        <label>
          <span className={labelClass}>
            Max Output Tokens — {maxOutputTokens.toLocaleString()}
          </span>
          <input
            type="range"
            min={MAX_OUTPUT_TOKENS_MIN}
            max={MAX_OUTPUT_TOKENS_MAX}
            step={MAX_OUTPUT_TOKENS_STEP}
            value={maxOutputTokens}
            onChange={(e) => onMaxOutputTokensChange(Number(e.target.value))}
            disabled={disabled}
            className={sliderClass}
          />
        </label>
      </div>
    </section>
  );
}
