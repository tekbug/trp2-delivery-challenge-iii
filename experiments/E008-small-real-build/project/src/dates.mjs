const DAY = 86_400_000;
const at = (day) => Date.UTC(...day.split("-").map((n, i) => Number(n) - (i === 1 ? 1 : 0)));

export const isDay = (text) => /^\d{4}-\d{2}-\d{2}$/.test(text ?? "") && new Date(at(text)).toISOString().startsWith(text);
export const addDays = (day, n) => new Date(at(day) + n * DAY).toISOString().slice(0, 10);
export const daysBetween = (from, to) => Math.round((at(to) - at(from)) / DAY);
export const todayIs = () => new Date().toISOString().slice(0, 10);
