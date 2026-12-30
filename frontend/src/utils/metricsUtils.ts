import type { ForecastItem, ForecastMetrics } from "../types/DTO";

export function computeForecastMetrics(
  items: ForecastItem[],
): ForecastMetrics | null {
  const valid = items.filter((item) => item.actual_load !== null);
  if (valid.length === 0) return null;

  let absErrorSum = 0;
  let pctErrorSum = 0;

  for (const item of valid) {
    const actual = item.actual_load as number;
    const error = Math.abs(actual - item.predicted_load);
    absErrorSum += error;
    pctErrorSum += error / Math.max(Math.abs(actual), 1e-6);
  }

  return {
    mae: absErrorSum / valid.length,
    mape: (pctErrorSum / valid.length) * 100,
    evaluatedCount: valid.length,
  };
}
