import type { ForecastItem } from "../types/DTO";

export interface ParsedTemplate {
  timestamps: string[];
  startForInput: string;
  hours: number;
}

/**
 * Normalizuje DateTime string (npr. "2021-12-01 00:00:00" -> "2021-12-01T00:00")
 * da bi se poklopio sa backend odgovorom i datetime-local inputom.
 */
function normalizeKey(raw: string): string {
  return raw.trim().replace(" ", "T").slice(0, 16);
}

export async function parseForecastTemplate(
  file: File,
): Promise<ParsedTemplate> {
  const text = await file.text();
  const lines = text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l.length > 0);

  if (lines.length < 2) {
    throw new Error("Obrazac (forecast_template.csv) nema dovoljno redova.");
  }

  // Preskačemo header ("DateTime,Load")
  const timestamps = lines
    .slice(1)
    .map((line) => line.split(",")[0].trim())
    .filter(Boolean);

  if (timestamps.length === 0) {
    throw new Error("U obrascu nisu pronađene DateTime vrednosti.");
  }

  return {
    timestamps,
    startForInput: normalizeKey(timestamps[0]),
    hours: timestamps.length,
  };
}

export function buildSubmissionCsv(
  templateTimestamps: string[] | null,
  forecasts: ForecastItem[],
): string {
  const header = "DateTime,Load";
  const forecastMap = new Map<string, number>();

  for (const item of forecasts) {
    forecastMap.set(normalizeKey(item.target_timestamp), item.predicted_load);
  }

  // Ako je učitan forecast_template.csv, strogo pratimo njegove DateTime redove i redosled
  if (templateTimestamps && templateTimestamps.length > 0) {
    const rows = templateTimestamps.map((rawTs) => {
      const val = forecastMap.get(normalizeKey(rawTs));
      const formattedLoad = val !== undefined ? val.toFixed(4) : "";
      return `${rawTs},${formattedLoad}`;
    });
    return [header, ...rows].join("\n");
  }

  // Fallback ako obrazac nije učitan
  const rows = forecasts.map((item) => {
    const ts = item.target_timestamp.replace("T", " ").slice(0, 19);
    return `${ts},${item.predicted_load.toFixed(4)}`;
  });
  return [header, ...rows].join("\n");
}

export function downloadCsvFile(content: string, filename: string): void {
  const finalName = filename.toLowerCase().endsWith(".csv")
    ? filename
    : `${filename}.csv`;
  const blob = new Blob([content], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", finalName);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
