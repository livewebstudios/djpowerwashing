// One season config (src/data/season.json) drives the bar, the Home band, the Booking Now pill
// and the Christmas page callout. Nothing seasonal renders when the build date (New Jersey time)
// is outside from..until. Pages built in season also carry data-until, and the inline guard in
// SeasonBar hides everything in the browser once that day has passed.
import season from '../data/season.json';

export const SEASON = season;

export function today(): string {
  const env = process.env.SEASON_TODAY; // for testing: SEASON_TODAY=2026-12-24 npm run build
  if (env && /^\d{4}-\d{2}-\d{2}$/.test(env)) return env;
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
}

export function seasonOn(): boolean {
  const t = today();
  return t >= season.from && t <= season.until;
}

// The description a page should carry today (the Christmas page switches to seasonless wording).
export function seasonalDescription(page: string, desc: string | null): string | null {
  const off = (season.offSeason as Record<string, { inSeasonDescription: string; description: string }>)[page];
  if (!off || seasonOn() || desc !== off.inSeasonDescription) return desc;
  return off.description;
}
