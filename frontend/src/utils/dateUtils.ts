export function computeEndIso(startLocal: string, totalHours: number): string {
  const dt = new Date(startLocal);
  dt.setHours(dt.getHours() + totalHours - 1);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}T${pad(
    dt.getHours(),
  )}:00:00`;
}

export function formatChartTimestamp(isoTimestamp: string): string {
  return isoTimestamp.slice(5, 16).replace("T", " ");
}
