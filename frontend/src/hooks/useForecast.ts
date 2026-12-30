import { useMemo, useState } from "react";
import { forecastApi } from "../api/forecastApi";
import { ingestionApi } from "../api/ingestionApi";
import type {
  ForecastChartPoint,
  ForecastGenerateResponse,
  ForecastItem,
  ForecastMetrics,
} from "../types/DTO";
import {
  buildSubmissionCsv,
  downloadCsvFile,
  parseForecastTemplate,
} from "../utils/csvTemplateUtils";
import { computeEndIso, formatChartTimestamp } from "../utils/dateUtils";
import { computeForecastMetrics } from "../utils/metricsUtils";

export function useForecast(selectedModelId: number | null) {
  const [start, setStart] = useState("2021-07-01T00:00");
  const [hours, setHours] = useState(168);
  const [spikeThreshold, setSpikeThreshold] = useState("");
  const [onlySpikes, setOnlySpikes] = useState(false);

  // Novi podaci za Test/Odbranu
  const [weatherTestFile, setWeatherTestFile] = useState<File | null>(null);
  const [weatherTestStatus, setWeatherTestStatus] = useState<string | null>(
    null,
  );
  const [templateFile, setTemplateFile] = useState<File | null>(null);
  const [templateTimestamps, setTemplateTimestamps] = useState<string[] | null>(
    null,
  );
  const [submissionFilename, setSubmissionFilename] = useState(
    "Velemir_Filip_BrojIndeksa.csv",
  );

  const [loading, setLoading] = useState(false);
  const [meta, setMeta] = useState<ForecastGenerateResponse | null>(null);
  const [data, setData] = useState<ForecastItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const startIso = `${start}:00`;
  const endIso = computeEndIso(start, hours);

  const chartData: ForecastChartPoint[] = useMemo(
    () =>
      data.map((d) => ({
        time: formatChartTimestamp(d.target_timestamp),
        predicted: Number(d.predicted_load.toFixed(1)),
        actual:
          d.actual_load !== null ? Number(d.actual_load.toFixed(1)) : null,
      })),
    [data],
  );

  const metrics: ForecastMetrics | null = useMemo(
    () => computeForecastMetrics(data),
    [data],
  );

  const tableRows: ForecastItem[] = useMemo(
    () => (onlySpikes ? data.filter((d) => d.is_spike === 1) : data),
    [data, onlySpikes],
  );

  async function handleSelectTemplate(file: File | null) {
    setTemplateFile(file);
    setError(null);
    if (!file) {
      setTemplateTimestamps(null);
      return;
    }

    try {
      const parsed = await parseForecastTemplate(file);
      setTemplateTimestamps(parsed.timestamps);
      setStart(parsed.startForInput);
      setHours(parsed.hours);
    } catch (err) {
      setTemplateTimestamps(null);
      setError(
        err instanceof Error ? err.message : "Greška pri čitanju obrasca.",
      );
    }
  }

  async function handleGenerate() {
    setLoading(true);
    setError(null);
    setWeatherTestStatus(null);
    try {
      // 1. Ako je priložen weather_test.csv, upiši ga u bazu pre predikcije
      if (weatherTestFile) {
        const summary = await ingestionApi.uploadCsv(
          "weather",
          weatherTestFile,
        );
        setWeatherTestStatus(
          `Uvezen ${weatherTestFile.name}: ${summary.rows_ingested} redova upisano u bazu.`,
        );
      }

      // 2. Generiši prognozu na backendu
      const gen = await forecastApi.generate({
        start: startIso,
        hours,
        model_run_id: selectedModelId,
        spike_threshold: spikeThreshold ? Number(spikeThreshold) : null,
      });
      setMeta(gen);

      // 3. Povuci satne prognoze iz baze
      const items = await forecastApi.getLatest(startIso, endIso);
      setData(items);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Greška pri generisanju prognoze.",
      );
    } finally {
      setLoading(false);
    }
  }

  function handleExportSubmissionCsv() {
    if (data.length === 0) return;
    const csvContent = buildSubmissionCsv(templateTimestamps, data);
    downloadCsvFile(
      csvContent,
      submissionFilename || "forecast_submission.csv",
    );
  }

  return {
    start,
    setStart,
    hours,
    setHours,
    spikeThreshold,
    setSpikeThreshold,
    onlySpikes,
    setOnlySpikes,
    weatherTestFile,
    setWeatherTestFile,
    weatherTestStatus,
    templateFile,
    templateTimestamps,
    submissionFilename,
    setSubmissionFilename,
    loading,
    meta,
    data,
    tableRows,
    chartData,
    metrics,
    error,
    handleSelectTemplate,
    handleGenerate,
    handleExportSubmissionCsv,
  };
}
