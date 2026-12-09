import type { HazardLayer } from './types';

export type RiskCategory = 'Lower' | 'Moderate' | 'Moderate-High' | 'High';

export function classifyRiskScore(score: number): { category: RiskCategory; color: string } {
  if (score < 25) return { category: 'Lower', color: '#2ecc71' };
  if (score < 50) return { category: 'Moderate', color: '#f1c40f' };
  if (score < 70) return { category: 'Moderate-High', color: '#e67e22' };
  return { category: 'High', color: '#e74c3c' };
}

export function classifyCompoundRisk(floodR: number, heatR: number): string {
  const fHigh = floodR >= 50;
  const hHigh = heatR >= 50;
  if (fHigh && hHigh) return 'Compound High Risk';
  if (fHigh) return 'Flood-Dominant';
  if (hHigh) return 'Heat-Dominant';
  return 'Lower Combined Risk';
}

export function isValidHazardLayer(layer: string): layer is HazardLayer {
  return [
    'flood_R',
    'flood_H',
    'flood_E',
    'flood_V',
    'heat_R',
    'heat_H',
    'heat_E',
    'heat_V',
    'lst_summer_mean_c',
    'compound',
    'elevation_mean_m',
  ].includes(layer);
}
