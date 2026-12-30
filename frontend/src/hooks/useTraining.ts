import { useEffect, useState } from "react";
import { trainingApi } from "../api/trainingApi";
import type { TrainJob, TrainRequest } from "../types/DTO";

export function useTraining(onTrainingCompleted: () => void) {
  const [modelName, setModelName] = useState("lstm_weather_lag168_ga");
  const [mode, setMode] = useState<"ga" | "manual">("ga");
  const [valDays, setValDays] = useState(30);
  const [testDays, setTestDays] = useState(30);
  const [gaPop, setGaPop] = useState(6);
  const [gaGen, setGaGen] = useState(4);

  const [units, setUnits] = useState(64);
  const [numLayers, setNumLayers] = useState(2);
  const [dropout, setDropout] = useState(0.2);
  const [learningRate, setLearningRate] = useState(0.001);
  const [batchSize, setBatchSize] = useState(64);
  const [epochs, setEpochs] = useState(50);

  const [job, setJob] = useState<TrainJob | null>(null);
  const [error, setError] = useState<string | null>(null);

  const isRunning = job?.status === "pending" || job?.status === "running";

  useEffect(() => {
    if (!job || !isRunning) return;

    const timer = setInterval(async () => {
      try {
        const updated = await trainingApi.getTrainingStatus(job.job_id);
        setJob(updated);
        if (updated.status === "completed") {
          onTrainingCompleted();
        }
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Greška pri proveri statusa.",
        );
      }
    }, 2500);

    return () => clearInterval(timer);
  }, [job, isRunning, onTrainingCompleted]);

  async function handleStart() {
    setError(null);
    const payload: TrainRequest =
      mode === "ga"
        ? {
            model_name: modelName,
            use_ga: true,
            val_days: valDays,
            test_days: testDays,
            ga_population_size: gaPop,
            ga_generations: gaGen,
          }
        : {
            model_name: modelName,
            use_ga: false,
            val_days: valDays,
            test_days: testDays,
            ga_population_size: gaPop,
            ga_generations: gaGen,
            hyperparams: {
              seq_len: 24,
              num_layers: numLayers,
              units,
              dropout,
              learning_rate: learningRate,
              batch_size: batchSize,
              epochs,
            },
          };

    try {
      const started = await trainingApi.startTraining(payload);
      setJob(started);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Greška pri pokretanju treninga.",
      );
    }
  }

  return {
    modelName,
    setModelName,
    mode,
    setMode,
    valDays,
    setValDays,
    testDays,
    setTestDays,
    gaPop,
    setGaPop,
    gaGen,
    setGaGen,
    units,
    setUnits,
    numLayers,
    setNumLayers,
    dropout,
    setDropout,
    learningRate,
    setLearningRate,
    batchSize,
    setBatchSize,
    epochs,
    setEpochs,
    job,
    error,
    isRunning,
    handleStart,
  };
}
