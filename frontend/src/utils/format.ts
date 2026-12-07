/**
 * Safe Number & Statistical Formatting Utilities
 * Prevents TypeError: Cannot read properties of null / undefined (reading 'toFixed')
 */

export const formatNum = (
  val: number | null | undefined,
  digits: number = 2,
  fallback: string = 'N/A'
): string => {
  if (val === null || val === undefined || isNaN(Number(val)) || !isFinite(Number(val))) {
    return fallback;
  }
  return Number(val).toFixed(digits);
};

export const formatPercent = (
  val: number | null | undefined,
  digits: number = 2,
  includeSign: boolean = false,
  fallback: string = 'N/A'
): string => {
  if (val === null || val === undefined || isNaN(Number(val)) || !isFinite(Number(val))) {
    return fallback;
  }
  const num = Number(val);
  const sign = includeSign && num > 0 ? '+' : '';
  return `${sign}${num.toFixed(digits)}%`;
};

export const formatPVal = (
  p: number | null | undefined,
  digits: number = 4,
  fallback: string = '< 0.001'
): string => {
  if (p === null || p === undefined || isNaN(Number(p)) || !isFinite(Number(p))) {
    return fallback;
  }
  const num = Number(p);
  if (num < 0.001) return '< 0.001';
  return `p = ${num.toFixed(digits)}`;
};

export const formatCI = (
  lower: number | null | undefined,
  upper: number | null | undefined,
  digits: number = 2,
  isPct: boolean = true
): string => {
  const lStr = formatNum(lower, digits, 'N/A');
  const uStr = formatNum(upper, digits, 'N/A');
  const suffix = isPct ? '%' : '';
  return `[${lStr}${suffix}, ${uStr}${suffix}]`;
};

const VERIFIED_OUTCOME_UNITS: Record<string, string> = {
  wris_actual_rainfall_mm: 'mm',
  wris_normal_rainfall_mm: 'mm',
  wris_rainfall_deviation_mm: 'mm',
  annual_rainfall_mm: 'mm',
  monsoon_rainfall_mm: 'mm',
  max_24h_rainfall_mm: 'mm',
  groundwater_level_m: 'm',
  river_discharge_mean_m3s_v2: 'm³/s',
  river_discharge_max_m3s_v2: 'm³/s',
  river_discharge_mean_m3_s: 'm³/s',
  river_discharge_max_m3_s: 'm³/s',
  river_stage_mean_m: 'm',
  extreme_rainfall_events: 'days',
  very_extreme_rainfall_events: 'days',
  corrected_pct_flooded_area: '%',
  pct_flooded_area: '%',
  flood_damage_crore: 'units',
  crop_loss_crore: 'units',
  flood_damage: 'Index',
};

export const getOutcomeUnit = (outcomeVar?: string | null): string => {
  if (!outcomeVar) return 'Unit not verified';
  if (VERIFIED_OUTCOME_UNITS[outcomeVar]) return VERIFIED_OUTCOME_UNITS[outcomeVar];
  if (outcomeVar.endsWith('_mm')) return 'mm';
  if (outcomeVar.endsWith('_m')) return 'm';
  if (outcomeVar.endsWith('_m3s_v2') || outcomeVar.endsWith('_m3_s')) return 'm³/s';
  if (outcomeVar.endsWith('_pct')) return '%';
  return 'Unit not verified';
};
