import {
  Download,
  FileSpreadsheet,
  LineChart as LineChartIcon,
} from "lucide-react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useForecast } from "../hooks/useForecast";
import type { ForecastSectionProps } from "../types/props";
import { ForecastMetricsCard } from "./ForecastMetricsCard";
import { ForecastTable } from "./ForecastTable";

export function ForecastSection({ selectedModelId }: ForecastSectionProps) {
  const f = useForecast(selectedModelId);

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-slate-900">
        <LineChartIcon className="h-5 w-5 text-emerald-600" />
        4. Prognoza i eksport
      </h2>

      {/* Novi blok za Test / Odbranu */}
      <div className="mb-4 grid gap-4 rounded-lg border border-slate-200 bg-slate-50/70 p-4 md:grid-cols-2">
        <label className="block text-sm">
          <span className="mb-1 flex items-center gap-1.5 font-medium text-slate-700">
            <FileSpreadsheet className="h-4 w-4 text-blue-600" />
            weather_test.csv (novi meteo podaci za bazu)
          </span>
          <input
            type="file"
            accept=".csv"
            onChange={(e) => f.setWeatherTestFile(e.target.files?.[0] ?? null)}
            className="block w-full text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-blue-50 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-blue-700 hover:file:bg-blue-100"
          />
          {f.weatherTestFile && (
            <span className="mt-1 block text-xs text-slate-500">
              Izabran: {f.weatherTestFile.name} (biće upisan u bazu pre
              prognoze)
            </span>
          )}
        </label>

        <label className="block text-sm">
          <span className="mb-1 flex items-center gap-1.5 font-medium text-slate-700">
            <FileSpreadsheet className="h-4 w-4 text-emerald-600" />
            forecast_template.csv (obrazac: 168 redova, DateTime,Load)
          </span>
          <input
            type="file"
            accept=".csv"
            onChange={(e) =>
              f.handleSelectTemplate(e.target.files?.[0] ?? null)
            }
            className="block w-full text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-emerald-50 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-emerald-700 hover:file:bg-emerald-100"
          />
          {f.templateTimestamps && (
            <span className="mt-1 block text-xs text-emerald-700">
              Obrazac učitan: {f.templateTimestamps.length} redova (početak
              automatski podešen)
            </span>
          )}
        </label>
      </div>

      <div className="mb-4 grid gap-4 md:grid-cols-4">
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">Početak prognoze</span>
          <input
            type="datetime-local"
            value={f.start}
            onChange={(e) => f.setStart(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">
            Broj sati (168 = 7 dana)
          </span>
          <input
            type="number"
            min={1}
            max={744}
            value={f.hours}
            onChange={(e) => f.setHours(Number(e.target.value))}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">
            Prag špica (opciono)
          </span>
          <input
            type="number"
            placeholder="npr. 5000"
            value={f.spikeThreshold}
            onChange={(e) => f.setSpikeThreshold(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">
            Naziv CSV fajla za predaju
          </span>
          <input
            type="text"
            value={f.submissionFilename}
            onChange={(e) => f.setSubmissionFilename(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <button
          onClick={f.handleGenerate}
          disabled={f.loading}
          className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
        >
          {f.loading ? "Obrađujem i generišem..." : "Generiši prognozu"}
        </button>

        {f.data.length > 0 && (
          <button
            type="button"
            onClick={f.handleExportSubmissionCsv}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-4 w-4" />
            Preuzmi {f.submissionFilename}
          </button>
        )}
      </div>

      {f.weatherTestStatus && (
        <div className="mb-3 rounded-md bg-blue-50 p-3 text-sm text-blue-800">
          {f.weatherTestStatus}
        </div>
      )}
      {f.meta && (
        <div className="mb-4 rounded-md bg-emerald-50 p-3 text-sm text-emerald-800">
          Model{" "}
          <strong>
            #{f.meta.model_run_id} ({f.meta.model_name})
          </strong>{" "}
          — generisano <strong>{f.meta.hours_forecasted}</strong> sati,
          detektovano <strong>{f.meta.spike_count}</strong> špiceva.
        </div>
      )}
      {f.error && (
        <div className="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          {f.error}
        </div>
      )}

      {f.metrics && <ForecastMetricsCard metrics={f.metrics} />}

      {f.chartData.length > 0 && (
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={f.chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="time" tick={{ fontSize: 11 }} minTickGap={30} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="predicted"
                name="Prognoza"
                stroke="#4f46e5"
                dot={false}
                strokeWidth={2}
              />
              <Line
                type="monotone"
                dataKey="actual"
                name="Stvarno"
                stroke="#10b981"
                dot={false}
                strokeWidth={2}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {f.data.length > 0 && (
        <ForecastTable
          rows={f.tableRows}
          onlySpikes={f.onlySpikes}
          onToggleOnlySpikes={f.setOnlySpikes}
        />
      )}
    </section>
  );
}
