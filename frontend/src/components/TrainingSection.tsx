import { Cpu, Loader2 } from "lucide-react";
import { useTraining } from "../hooks/useTraining";
import type { TrainingSectionProps } from "../types/props";

export function TrainingSection({ onTrainingCompleted }: TrainingSectionProps) {
  const t = useTraining(onTrainingCompleted);

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-slate-900">
        <Cpu className="h-5 w-5 text-indigo-600" />
        2. Trening modela
      </h2>

      <div className="mb-4 grid gap-4 md:grid-cols-4">
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">Naziv modela</span>
          <input
            value={t.modelName}
            onChange={(e) => t.setModelName(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">Režim</span>
          <select
            value={t.mode}
            onChange={(e) => t.setMode(e.target.value as "ga" | "manual")}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          >
            <option value="ga">Genetski algoritam (automatski)</option>
            <option value="manual">Ručni hiperparametri</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">Validacija (dana)</span>
          <input
            type="number"
            value={t.valDays}
            onChange={(e) => t.setValDays(Number(e.target.value))}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-slate-600">Test (dana)</span>
          <input
            type="number"
            value={t.testDays}
            onChange={(e) => t.setTestDays(Number(e.target.value))}
            className="w-full rounded-md border border-slate-300 px-3 py-1.5"
          />
        </label>
      </div>

      {t.mode === "ga" ? (
        <div className="mb-4 grid gap-4 md:grid-cols-2">
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">
              Veličina populacije
            </span>
            <input
              type="number"
              value={t.gaPop}
              onChange={(e) => t.setGaPop(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Broj generacija</span>
            <input
              type="number"
              value={t.gaGen}
              onChange={(e) => t.setGaGen(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
        </div>
      ) : (
        <div className="mb-4 grid gap-4 md:grid-cols-3">
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">LSTM units</span>
            <input
              type="number"
              value={t.units}
              onChange={(e) => t.setUnits(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Broj slojeva</span>
            <input
              type="number"
              min={1}
              max={2}
              value={t.numLayers}
              onChange={(e) => t.setNumLayers(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Dropout</span>
            <input
              type="number"
              step={0.05}
              value={t.dropout}
              onChange={(e) => t.setDropout(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Learning rate</span>
            <input
              type="number"
              step={0.0005}
              value={t.learningRate}
              onChange={(e) => t.setLearningRate(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Batch size</span>
            <input
              type="number"
              value={t.batchSize}
              onChange={(e) => t.setBatchSize(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
          <label className="text-sm">
            <span className="mb-1 block text-slate-600">Epohe</span>
            <input
              type="number"
              value={t.epochs}
              onChange={(e) => t.setEpochs(Number(e.target.value))}
              className="w-full rounded-md border border-slate-300 px-3 py-1.5"
            />
          </label>
        </div>
      )}

      <button
        onClick={t.handleStart}
        disabled={t.isRunning}
        className="inline-flex items-center gap-2 rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
      >
        {t.isRunning && <Loader2 className="h-4 w-4 animate-spin" />}
        {t.isRunning ? "Trening u toku..." : "Pokreni trening"}
      </button>

      {t.job && (
        <div
          className={`mt-4 rounded-md p-3 text-sm ${
            t.job.status === "completed"
              ? "bg-emerald-50 text-emerald-800"
              : t.job.status === "failed"
                ? "bg-red-50 text-red-700"
                : "bg-indigo-50 text-indigo-800"
          }`}
        >
          <strong>{t.job.message}</strong>
          {t.job.model_run_id && ` (ModelRun #${t.job.model_run_id})`}
          {t.job.error && (
            <div className="mt-1 font-mono text-xs">{t.job.error}</div>
          )}
        </div>
      )}
      {t.error && (
        <div className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          {t.error}
        </div>
      )}
    </section>
  );
}
