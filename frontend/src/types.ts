export type NavSection =
  | 'overview'
  | 'explorer3d'
  | 'flood'
  | 'heat'
  | 'multihazard'
  | 'adaptation'
  | 'data';

export type HazardLayer =
  | 'flood_R'
  | 'flood_H'
  | 'flood_E'
  | 'flood_V'
  | 'heat_R'
  | 'heat_H'
  | 'heat_E'
  | 'heat_V'
  | 'lst_summer_mean_c'
  | 'compound'
  | 'elevation_mean_m';

export type ViewMode3D = '2d' | 'terrain3d' | 'buildings3d' | 'prisms3d';
export type BasemapId = 'light' | 'satellite' | 'dark';

export interface IndicatorScore {
  indicator: string;
  label: string;
  score: number;
}

export interface RecommendationStep {
  step: number;
  phase: string;
  detail: string;
  image_detail: string;
}

export interface ResearchCitation {
  source: string;
  finding: string;
}

export interface Recommendation {
  id: string;
  title: string;
  trigger: string;
  action: string;
  diagram_key: string;
  expected_impact: string;
  steps: RecommendationStep[];
  research_basis: ResearchCitation[];
}

export interface HazardExplanation {
  cell_id: string;
  cell_name: string;
  hazard: string;
  score: number;
  category: string;
  H: number;
  E: number;
  V: number;
  top_factors: IndicatorScore[];
  all_indicators: IndicatorScore[];
  explanation: string;
  recommendations: Recommendation[];
}

export interface AreaDetail {
  properties: Record<string, any>;
  flood: HazardExplanation;
  heat: HazardExplanation;
}

export interface SummaryResponse {
  validation: {
    pipeline_execution_seconds: number;
    data_quality: {
      total_spatial_units: number;
      crs: string;
      metric_crs: string;
      cell_area_sqkm_mean: number;
      missing_values_count: number;
      completeness_pct: number;
      osm_elements_ingested: number;
      elevation_samples_ingested: number;
      era5_spatial_samples_ingested: number;
    };
    distributions: {
      flood_category_counts: Record<string, number>;
      heat_category_counts: Record<string, number>;
      flood_hotspot_cells: number;
      flood_hotspot_population: number;
      heat_hotspot_cells: number;
      heat_hotspot_population: number;
      dual_hotspot_cells: number;
      total_estimated_population: number;
    };
    bcap_validation: {
      flood_ref_cell_count: number;
      flood_ref_mean_score: number;
      flood_nonref_mean_score: number;
      flood_top35_overlap_pct: number;
      heat_ref_cell_count: number;
      heat_ref_mean_score: number;
      heat_nonref_mean_score: number;
      heat_ref_mean_lst_c: number;
      heat_nonref_mean_lst_c: number;
      heat_top35_overlap_pct: number;
    };
    sensitivity_analysis: Array<{
      scheme: string;
      flood_spearman_r: number;
      flood_top20_overlap_pct: number;
      heat_spearman_r: number;
      heat_top20_overlap_pct: number;
    }>;
  };
  bcap_reference: Record<string, any>;
}
