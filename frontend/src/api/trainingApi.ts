import type { ModelRun, TrainJob, TrainRequest } from "../types/DTO";
import { apiClient } from "./client";

export const trainingApi = {
  startTraining(payload: TrainRequest): Promise<TrainJob> {
    return apiClient.post<TrainJob>("/api/train", payload);
  },

  getTrainingStatus(jobId: string): Promise<TrainJob> {
    return apiClient.get<TrainJob>(`/api/train/status/${jobId}`);
  },

  listModels(): Promise<ModelRun[]> {
    return apiClient.get<ModelRun[]>("/api/models");
  },

  deleteModel(runId: number): Promise<void> {
    return apiClient.delete(`/api/models/${runId}`);
  },
};
