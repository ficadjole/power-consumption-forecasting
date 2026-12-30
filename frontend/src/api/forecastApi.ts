import type {
  ForecastGenerateRequest,
  ForecastGenerateResponse,
  ForecastItem,
} from "../types/DTO";
import { apiClient } from "./client";

export const forecastApi = {
  generate(
    payload: ForecastGenerateRequest,
  ): Promise<ForecastGenerateResponse> {
    return apiClient.post<ForecastGenerateResponse>(
      "/api/forecasts/generate",
      payload,
    );
  },

  getLatest(start: string, end: string): Promise<ForecastItem[]> {
    return apiClient.get<ForecastItem[]>("/api/forecasts", { start, end });
  },

  getExportUrl(
    start: string,
    end: string,
    filename = "forecasts_export.csv",
  ): string {
    return apiClient.buildUrl("/api/forecasts/export", {
      start,
      end,
      filename,
    });
  },
};
