import { useState } from "react";
import { ingestionApi } from "../api/ingestionApi";
import type { BatchIngestionResult } from "../types/DTO";

function extractCsvFiles(fileList: FileList | null): File[] {
  if (!fileList) return [];
  return Array.from(fileList)
    .filter((f) => f.name.toLowerCase().endsWith(".csv"))
    .sort((a, b) =>
      (a.webkitRelativePath || a.name).localeCompare(
        b.webkitRelativePath || b.name,
      ),
    );
}

export function useUpload() {
  const [loadFiles, setLoadFiles] = useState<File[]>([]);
  const [weatherFiles, setWeatherFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState<"load" | "weather" | null>(null);
  const [progress, setProgress] = useState<{
    current: number;
    total: number;
  } | null>(null);
  const [result, setResult] = useState<BatchIngestionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  function selectFiles(kind: "load" | "weather", fileList: FileList | null) {
    const csvFiles = extractCsvFiles(fileList);
    setError(null);
    if (csvFiles.length === 0) {
      setError("U izabranom izboru nema nijednog .csv fajla.");
    }
    if (kind === "load") setLoadFiles(csvFiles);
    else setWeatherFiles(csvFiles);
  }

  async function handleUpload(kind: "load" | "weather") {
    const files = kind === "load" ? loadFiles : weatherFiles;
    if (files.length === 0) return;

    setLoading(kind);
    setError(null);
    setResult(null);
    setProgress({ current: 0, total: files.length });

    let rowsIngested = 0;
    let filesProcessed = 0;
    let minStart: string | null = null;
    let maxEnd: string | null = null;
    const failedFiles: string[] = [];

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      try {
        const summary = await ingestionApi.uploadCsv(kind, file);
        filesProcessed += 1;
        rowsIngested += summary.rows_ingested;
        if (summary.start && (!minStart || summary.start < minStart)) {
          minStart = summary.start;
        }
        if (summary.end && (!maxEnd || summary.end > maxEnd)) {
          maxEnd = summary.end;
        }
      } catch {
        failedFiles.push(file.webkitRelativePath || file.name);
      }
      setProgress({ current: i + 1, total: files.length });
    }

    setResult({
      files_processed: filesProcessed,
      rows_ingested: rowsIngested,
      start: minStart,
      end: maxEnd,
      failed_files: failedFiles,
    });
    setLoading(null);
    setProgress(null);
  }

  return {
    loadFiles,
    weatherFiles,
    loading,
    progress,
    result,
    error,
    selectFiles,
    handleUpload,
  };
}
