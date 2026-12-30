import { ForecastSection } from "./components/ForecastSection";
import { ModelsTable } from "./components/ModelsTable";
import { TrainingSection } from "./components/TrainingSection";
import { UploadSection } from "./components/UploadSection";
import { useModels } from "./hooks/useModels";

export default function App() {
  const {
    models,
    selectedModelId,
    setSelectedModelId,
    loadModels,
    handleDeleteModel,
  } = useModels();

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900">
      <div className="mx-auto max-w-6xl space-y-6">
        <header>
          <h1 className="text-2xl font-bold tracking-tight">
            Power Load Forecasting
          </h1>
          <p className="text-sm text-slate-600">
            Uvoz CSV podataka, LSTM trening (GA ili ručni parametri), izbor
            modela i 168h prognoza.
          </p>
        </header>

        <UploadSection />
        <TrainingSection onTrainingCompleted={loadModels} />
        <ModelsTable
          models={models}
          selectedModelId={selectedModelId}
          onSelect={setSelectedModelId}
          onDelete={handleDeleteModel}
        />
        <ForecastSection selectedModelId={selectedModelId} />
      </div>
    </div>
  );
}
