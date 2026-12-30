import { useRef } from "react";
import { FileSpreadsheet, FolderOpen, UploadCloud } from "lucide-react";
import { useUpload } from "../hooks/useUpload";

const folderInputProps = {
  webkitdirectory: "",
  directory: "",
} as Record<string, string>;

export function UploadSection() {
  const {
    loadFiles,
    weatherFiles,
    loading,
    progress,
    result,
    error,
    selectFiles,
    handleUpload,
  } = useUpload();

  const loadFileRef = useRef<HTMLInputElement>(null);
  const loadFolderRef = useRef<HTMLInputElement>(null);
  const weatherFileRef = useRef<HTMLInputElement>(null);
  const weatherFolderRef = useRef<HTMLInputElement>(null);

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-slate-900">
        <UploadCloud className="h-5 w-5 text-blue-600" />
        1. Uvoz CSV podataka
      </h2>

      <div className="grid gap-4 md:grid-cols-2">
        {/* Potrošnja */}
        <div className="rounded-lg border border-slate-200 p-4">
          <p className="mb-3 text-sm font-medium text-slate-700">
            Potrošnja (CSV fajlovi ili folder)
          </p>

          <input
            ref={loadFileRef}
            type="file"
            accept=".csv"
            multiple
            className="hidden"
            onChange={(e) => selectFiles("load", e.target.files)}
          />
          <input
            ref={loadFolderRef}
            type="file"
            accept=".csv"
            multiple
            className="hidden"
            {...folderInputProps}
            onChange={(e) => selectFiles("load", e.target.files)}
          />

          <div className="mb-3 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => loadFileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <FileSpreadsheet className="h-4 w-4" />
              Izaberi CSV
            </button>
            <button
              type="button"
              onClick={() => loadFolderRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <FolderOpen className="h-4 w-4" />
              Izaberi folder
            </button>
          </div>

          <p className="mb-3 text-xs text-slate-500">
            {loadFiles.length > 0
              ? `Pronađeno ${loadFiles.length} CSV fajlova`
              : "Nijedan fajl nije izabran"}
          </p>

          <button
            disabled={loadFiles.length === 0 || loading !== null}
            onClick={() => handleUpload("load")}
            className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading === "load" && progress
              ? `Uvozim ${progress.current}/${progress.total}...`
              : "Uvezi potrošnju"}
          </button>
        </div>

        {/* Vremenski podaci */}
        <div className="rounded-lg border border-slate-200 p-4">
          <p className="mb-3 text-sm font-medium text-slate-700">
            Vremenski podaci (CSV fajlovi ili folder)
          </p>

          <input
            ref={weatherFileRef}
            type="file"
            accept=".csv"
            multiple
            className="hidden"
            onChange={(e) => selectFiles("weather", e.target.files)}
          />
          <input
            ref={weatherFolderRef}
            type="file"
            accept=".csv"
            multiple
            className="hidden"
            {...folderInputProps}
            onChange={(e) => selectFiles("weather", e.target.files)}
          />

          <div className="mb-3 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => weatherFileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <FileSpreadsheet className="h-4 w-4" />
              Izaberi CSV
            </button>
            <button
              type="button"
              onClick={() => weatherFolderRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <FolderOpen className="h-4 w-4" />
              Izaberi folder
            </button>
          </div>

          <p className="mb-3 text-xs text-slate-500">
            {weatherFiles.length > 0
              ? `Pronađeno ${weatherFiles.length} CSV fajlova`
              : "Nijedan fajl nije izabran"}
          </p>

          <button
            disabled={weatherFiles.length === 0 || loading !== null}
            onClick={() => handleUpload("weather")}
            className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading === "weather" && progress
              ? `Uvozim ${progress.current}/${progress.total}...`
              : "Uvezi vreme"}
          </button>
        </div>
      </div>

      {result && (
        <div className="mt-4 rounded-md bg-emerald-50 p-3 text-sm text-emerald-800">
          Obrađeno <strong>{result.files_processed}</strong> fajlova, uvezeno{" "}
          <strong>{result.rows_ingested}</strong> redova ({result.start} —{" "}
          {result.end}).
          {result.failed_files.length > 0 && (
            <div className="mt-1 text-red-700">
              Neuspešni fajlovi ({result.failed_files.length}):{" "}
              {result.failed_files.join(", ")}
            </div>
          )}
        </div>
      )}
      {error && (
        <div className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}
    </section>
  );
}
