export interface IngestionSummary {
  source_file: string;
  rows_ingested: number;
  start: string | null;
  end: string | null;
}

export interface TrainRequest {
  model_name: string;
  hyperparams?: Record<string, number> | null;
  use_ga?: boolean | null;
  val_days: number;
  test_days: number;
  ga_population_size: number;
  ga_generations: number;
}

export interface TrainJob {
  job_id: string;
  status: "pending" | "running" | "completed" | "failed";
  message: string;
  model_run_id: number | null;
  error: string | null;
}

export interface ModelRun {
  id: number;
  model_name: string;
  hyperparams_json: string;
  mae: number | null;
  rmse: number | null;
  mape: number | null;
  train_start: string | null;
  train_end: string | null;
  created_at: string;
}

export interface ForecastGenerateRequest {
  start: string;
  hours: number;
  model_run_id?: number | null;
  use_best_model?: boolean;
  spike_threshold?: number | null;
}

export interface ForecastGenerateResponse {
  model_run_id: number;
  model_name: string;
  start: string;
  end: string;
  hours_forecasted: number;
  spike_count: number;
}

export interface ForecastItem {
  id: number;
  model_run_id: number;
  target_timestamp: string;
  predicted_load: number;
  actual_load: number | null;
  is_spike: number;
  created_at: string;
}

export interface ForecastChartPoint {
  time: string;
  predicted: number;
  actual: number | null;
}

export interface ForecastMetrics {
  mae: number;
  mape: number;
  evaluatedCount: number;
}

export interface BatchIngestionResult {
  files_processed: number;
  rows_ingested: number;
  start: string | null;
  end: string | null;
  failed_files: string[];
}
