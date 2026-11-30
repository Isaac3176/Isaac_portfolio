// Every number is rendered through these so precision is consistent.
// Callers put the result inside a mono element.

const MINUS = "−";

export function money(n: number): string {
  const abs = Math.abs(n);
  const body = Number.isInteger(abs) ? String(abs) : abs.toFixed(2);
  return (n < 0 ? MINUS : "") + "$" + body;
}

export function signedMoney(n: number): string {
  const body = "$" + Math.abs(n).toFixed(2);
  if (Math.abs(n) < 0.005) return body;
  return (n > 0 ? "+" : MINUS) + body;
}

export function pct(fraction: number, digits = 0): string {
  return (fraction * 100).toFixed(digits) + "%";
}
