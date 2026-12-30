import { AlertTriangle } from "lucide-react";
import type { ForecastTableProps } from "../types/props";
import { formatChartTimestamp } from "../utils/dateUtils";

export function ForecastTable({
  rows,
  onlySpikes,
  onToggleOnlySpikes,
}: ForecastTableProps) {
  return (
    <div className="mt-6">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-800">
          Satni pregled prognoze ({rows.length} redova)
        </h3>
        <label className="inline-flex cursor-pointer items-center gap-2 text-xs text-slate-600">
          <input
            type="checkbox"
            checked={onlySpikes}
            onChange={(e) => onToggleOnlySpikes(e.target.checked)}
            className="rounded border-slate-300 text-amber-600 focus:ring-amber-500"
          />
          Prikaži samo špiceve
        </label>
      </div>

      <div className="max-h-96 overflow-auto rounded-lg border border-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="sticky top-0 bg-slate-50 text-xs uppercase text-slate-500">
            <tr className="border-b border-slate-200">
              <th className="px-3 py-2">Vreme</th>
              <th className="px-3 py-2 text-right">Prognoza</th>
              <th className="px-3 py-2 text-right">Stvarno</th>
              <th className="px-3 py-2 text-right">Greška (%)</th>
              <th className="px-3 py-2 text-center">Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td
                  colSpan={5}
                  className="px-3 py-6 text-center text-sm text-slate-500"
                >
                  Nema satnih redova za izabrani filter.
                </td>
              </tr>
            ) : (
              rows.map((row) => {
                const isSpike = row.is_spike === 1;
                const pctError =
                  row.actual_load !== null
                    ? (Math.abs(row.actual_load - row.predicted_load) /
                        Math.max(Math.abs(row.actual_load), 1e-6)) *
                      100
                    : null;

                return (
                  <tr
                    key={row.id}
                    className={`border-b border-slate-100 ${
                      isSpike
                        ? "bg-amber-50 hover:bg-amber-100/70"
                        : "hover:bg-slate-50"
                    }`}
                  >
                    <td className="px-3 py-2 font-mono text-xs text-slate-700">
                      {formatChartTimestamp(row.target_timestamp)}
                    </td>
                    <td
                      className={`px-3 py-2 text-right font-medium ${
                        isSpike ? "text-amber-900" : "text-slate-900"
                      }`}
                    >
                      {row.predicted_load.toFixed(1)}
                    </td>
                    <td className="px-3 py-2 text-right text-slate-600">
                      {row.actual_load !== null
                        ? row.actual_load.toFixed(1)
                        : "—"}
                    </td>
                    <td className="px-3 py-2 text-right text-slate-600">
                      {pctError !== null ? `${pctError.toFixed(2)}%` : "—"}
                    </td>
                    <td className="px-3 py-2 text-center">
                      {isSpike ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-amber-200/80 px-2 py-0.5 text-xs font-semibold text-amber-900">
                          <AlertTriangle className="h-3 w-3" />
                          Špic
                        </span>
                      ) : (
                        <span className="text-xs text-slate-400">Normalno</span>
                      )}
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
