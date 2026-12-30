import { useCallback, useEffect, useState } from "react";
import { trainingApi } from "../api/trainingApi";
import type { ModelRun } from "../types/DTO";

export function useModels() {
  const [models, setModels] = useState<ModelRun[]>([]);
  const [selectedModelId, setSelectedModelId] = useState<number | null>(null);

  const loadModels = useCallback(async () => {
    try {
      const items = await trainingApi.listModels();
      setModels(items);
    } catch {
      // backend možda još nije pokrenut
    }
  }, []);

  useEffect(() => {
    loadModels();
  }, [loadModels]);

  const handleDeleteModel = useCallback(
    async (id: number) => {
      await trainingApi.deleteModel(id);
      if (selectedModelId === id) setSelectedModelId(null);
      await loadModels();
    },
    [selectedModelId, loadModels],
  );

  return {
    models,
    selectedModelId,
    setSelectedModelId,
    loadModels,
    handleDeleteModel,
  };
}
