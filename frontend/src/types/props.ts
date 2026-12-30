import type { ModelRun } from "./DTO";

export interface TrainingSectionProps {
  onTrainingCompleted: () => void;
}

export interface ModelsTableProps {
  models: ModelRun[];
  selectedModelId: number | null;
  onSelect: (id: number | null) => void;
  onDelete: (id: number) => void;
}

export interface ForecastSectionProps {
  selectedModelId: number | null;
}

import type { ForecastItem, ForecastMetrics } from "./api";

export interface ForecastMetricsCardProps {
  metrics: ForecastMetrics;
}

export interface ForecastTableProps {
  rows: ForecastItem[];
  onlySpikes: boolean;
  onToggleOnlySpikes: (checked: boolean) => void;
}
