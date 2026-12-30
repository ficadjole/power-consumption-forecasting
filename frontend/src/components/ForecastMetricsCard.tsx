import { Activity } from "lucide-react";
import type { ForecastMetricsCardProps } from "../types/props";

export function ForecastMetricsCard({ metrics }: ForecastMetricsCardProps) {
  return (
    <div className="mb-4 grid gap-4 sm:grid-cols-3">
      <div className="rounded-lg border border-indigo-100 bg-indigo-50/60 p-4">
        <div className="mb-1 flex items-center gap-1.5 text-xs font-medium text-indigo-700">
          <Activity className="h-3.5 w-3.5" />
          MAPE (procenat greške)
        </div>
        <p className="text-2xl font-bold text-indigo-950">
          {metrics.mape.toFixed(2)}%
        </p>
      </div>

      <div className="rounded-lg border border-emerald-100 bg-emerald-50/60 p-4">
        <div className="mb-1 text-xs font-medium text-emerald-700">
          MAE (prosečna apsolutna greška)
        </div>
        <p className="text-2xl font-bold text-emerald-950">
          {metrics.mae.toFixed(1)}
        </p>
      </div>

      <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
        <div className="mb-1 text-xs font-medium text-slate-600">
          Evaluirani sati
        </div>
        <p className="text-2xl font-bold text-slate-900">
          {metrics.evaluatedCount}
        </p>
      </div>
    </div>
  );
}
