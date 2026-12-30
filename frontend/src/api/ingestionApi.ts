import type { IngestionSummary } from "../types/DTO";
import { apiClient } from "./client";

export const ingestionApi = {
  uploadCsv(kind: "load" | "weather", file: File): Promise<IngestionSummary> {
    const formData = new FormData();
    formData.append("file", file);
    return apiClient.postForm<IngestionSummary>(
      `/api/ingest/${kind}`,
      formData,
    );
  },
};
