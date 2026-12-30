import { Trash2 } from "lucide-react";
import type { ModelsTableProps } from "../types/props";

export function ModelsTable({
  models,
  selectedModelId,
  onSelect,
  onDelete,
}: ModelsTableProps) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-900">
          3. Istrenirani modeli
        </h2>
        <button
          onClick={() => onSelect(null)}
          className={`rounded-md px-3 py-1 text-xs font-medium ${
            selectedModelId === null
              ? "bg-slate-900 text-white"
              : "border border-slate-300 text-slate-700 hover:bg-slate-50"
          }`}
        >
          Automatski (poslednji)
        </button>
      </div>

      {models.length === 0 ? (
        <p className="text-sm text-slate-500">Još nema istreniranih modela.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-3">ID</th>
                <th className="py-2 pr-3">Naziv</th>
                <th className="py-2 pr-3">MAPE (%)</th>
                <th className="py-2 pr-3">MAE</th>
                <th className="py-2 pr-3">RMSE</th>
                <th className="py-2 pr-3">Kreiran</th>
                <th className="py-2 text-right">Akcije</th>
              </tr>
            </thead>
            <tbody>
              {models.map((m) => {
                const selected = selectedModelId === m.id;
                return (
                  <tr
                    key={m.id}
                    className={`border-b border-slate-100 ${selected ? "bg-indigo-50/70" : ""}`}
                  >
                    <td className="py-2 pr-3 font-mono">#{m.id}</td>
                    <td className="py-2 pr-3 font-medium">{m.model_name}</td>
                    <td className="py-2 pr-3">
                      {m.mape !== null ? m.mape.toFixed(2) : "-"}
                    </td>
                    <td className="py-2 pr-3">
                      {m.mae !== null ? m.mae.toFixed(1) : "-"}
                    </td>
                    <td className="py-2 pr-3">
                      {m.rmse !== null ? m.rmse.toFixed(1) : "-"}
                    </td>
                    <td className="py-2 pr-3 text-slate-500">
                      {new Date(m.created_at).toLocaleString()}
                    </td>
                    <td className="py-2 text-right">
                      <button
                        onClick={() => onSelect(m.id)}
                        className="mr-2 rounded-md border border-indigo-200 px-2.5 py-1 text-xs font-medium text-indigo-700 hover:bg-indigo-50"
                      >
                        {selected ? "Izabran" : "Izaberi"}
                      </button>
                      <button
                        onClick={() => onDelete(m.id)}
                        className="rounded-md p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                        title="Obriši model"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
