"""Explainable risk attribution and research-backed adaptation recommendations."""

from typing import Any, Dict, List
import pandas as pd


FLOOD_INDICATOR_LABELS = {
    "f_ind_extreme_rain": "Extreme rainfall intensity (P99)",
    "f_ind_heavy_rain_days": "Heavy rainfall frequency (>=30 mm/day)",
    "f_ind_low_elevation": "Low-lying terrain elevation",
    "f_ind_topo_depression": "Local topographic depression / runoff accumulation",
    "f_ind_pop_density": "High residential population density",
    "f_ind_critical_infra": "Exposed hospitals & schools",
    "f_ind_impervious": "Extensive impervious / paved surface",
    "f_ind_low_ndvi": "Low vegetation / permeable cover",
    "f_ind_drain_density": "Drainage network / lake-channel stress",
}

HEAT_INDICATOR_LABELS = {
    "h_ind_lst_summer": "Elevated Land Surface Temperature (LST proxy)",
    "h_ind_hot_days": "Frequent hot days (>=35°C)",
    "h_ind_mean_tmax": "Elevated mean maximum air temperature",
    "h_ind_pop_density": "High population heat exposure",
    "h_ind_critical_infra": "Exposed schools & healthcare facilities",
    "h_ind_low_ndvi": "Limited vegetation / tree canopy (low NDVI)",
    "h_ind_impervious": "High heat-retaining impervious surface",
    "h_ind_built_hub": "Dense industrial / commercial / built-up cluster",
}

INTERVENTION_PLAYBOOKS: Dict[str, Dict[str, Any]] = {
    "flood_rajakaluve_desilting": {
        "title": "Rajakaluve Desilting & Lake-Chain Floodplain Protection",
        "diagram_key": "rajakaluve_cross_section",
        "expected_impact": "Restores 25–40% hydraulic conveyance capacity in primary storm channels and buffers peak monsoon surge.",
        "steps": [
            {
                "step": 1,
                "phase": "Survey & Bottleneck Mapping",
                "detail": "Conduct DGPS + LiDAR/drone bathymetric cross-section surveys every 100 m along primary and secondary rajakaluves to locate silt bars, culvert constrictions, and encroachments.",
                "image_detail": "Cross-section profile showing designed trapezoidal channel width vs. silted/encroached bed level.",
            },
            {
                "step": 2,
                "phase": "Pre-Monsoon Mechanical Desilting",
                "detail": "Excavate accumulated sediment to design bed slope (0.1–0.3%), install upstream trash/silt traps at lake inlets, and dispose dredged spoil at authorized inert sites.",
                "image_detail": "Longitudinal drain profile with upstream silt-trap chamber (1.5 m depth) and baffle screen.",
            },
            {
                "step": 3,
                "phase": "Vegetated Buffer & Embankment Stabilization",
                "detail": "Enforce 30–50 m no-build buffer zones along lake chains and line embankments with vetiver/riparian bio-engineering instead of vertical concrete walls where space permits.",
                "image_detail": "Riparian buffer cross-section: 30 m vegetated setback, gabion toe-wall, and flood-bench terrace.",
            },
        ],
        "research_basis": [
            {
                "source": "BBMP / WRI India / C40 — Bengaluru Climate Action & Resilience Plan (BCAP, 2023)",
                "finding": "Identifies rajakaluve obstruction and lost lake-chain interconnectivity as primary drivers of Bengaluru's 372 chronic flood-vulnerable spots.",
            },
            {
                "source": "CPHEEO Manual on Storm Water Drainage Systems (MoHUA, 2019)",
                "finding": "Recommends pre-monsoon desilting, silt-trap chambers at outfalls, and vegetated riparian buffers to maintain design Manning's roughness and conveyance.",
            },
        ],
    },
    "flood_permeable_bioswales": {
        "title": "Permeable Pavements, Roadside Bioswales & Rain Gardens",
        "diagram_key": "bioswale_layers",
        "expected_impact": "Cuts localized surface runoff volume by 30–55% and delays peak discharge into overloaded street drains.",
        "steps": [
            {
                "step": 1,
                "phase": "Sub-Grade Percolation & Curb-Cut Design",
                "detail": "Test soil infiltration rate (target >=15 mm/hr) along high-imperviousness streets and cut 300 mm-wide curb inlets at 10–15 m intervals to divert sheet runoff.",
                "image_detail": "Street curb-cut inlet detail showing 300 mm throat opening, sediment forebay, and slope into swale.",
            },
            {
                "step": 2,
                "phase": "Engineered Filter Media & Underdrain",
                "detail": "Excavate 600–900 mm trench; lay geotextile liner, 300 mm washed crushed aggregate (20–40 mm) reservoir with perforated 150 mm PVC underdrain, and 450 mm sandy-loam bio-retention media.",
                "image_detail": "Vertical soil-layer schematic: 75 mm mulch -> 450 mm sandy-loam media -> 300 mm gravel reservoir -> perforated underdrain.",
            },
            {
                "step": 3,
                "phase": "Permeable Pavers & Native Planting",
                "detail": "Replace parking/shoulder asphalt with interlocking permeable concrete pavers (10–15% void space) and plant deep-rooted native sedges/vetiver inside bioswales.",
                "image_detail": "Plan & section view of permeable paver joints + native vegetation root-zone filtration.",
            },
        ],
        "research_basis": [
            {
                "source": "IPCC AR6 WGII, Chapter 6 (Cities, Settlements & Key Infrastructure, 2022)",
                "finding": "Nature-based urban drainage (bioswales, permeable surfaces) significantly reduces pluvial flash-flood peaks in dense cities.",
            },
            {
                "source": "NIUA / MoHUA — Urban Stormwater & Sponge Cities Framework",
                "finding": "Demonstrates 30–55% peak runoff attenuation when street-scale bio-retention trenches are paired with permeable shoulders.",
            },
        ],
    },
    "flood_emergency_readiness": {
        "title": "Pre-Monsoon Ward Readiness & Critical Facility Access",
        "diagram_key": "emergency_staging",
        "expected_impact": "Minimizes hospital/school service disruption and cuts emergency pump-deployment response time.",
        "steps": [
            {
                "step": 1,
                "phase": "Critical Facility Access & Plinth Audit",
                "detail": "Map all schools, PHCs, and hospitals inside the cell; elevate electrical distribution panels/backup generators >=1.0 m above historical high-water marks.",
                "image_detail": "Facility elevation diagram showing plinth level, raised DG/panel platform (+1.0 m), and sandbag/flood-gate threshold.",
            },
            {
                "step": 2,
                "phase": "Mobile Pump Staging & Telemetry",
                "detail": "Pre-stage high-capacity dewatering pumps (50–100 HP) at known low-elevation choke points and link KSNDMC rain-gauge alerts to automated ward SMS/dashboard triggers.",
                "image_detail": "Ward response schematic: KSNDMC 30 mm/hr rainfall trigger -> mobile pump deployment -> safe evacuation corridor.",
            },
            {
                "step": 3,
                "phase": "Safe Access Corridors & Community Drills",
                "detail": "Designate flood-free arterial routes for ambulances, clear catch-pit grates weekly during June–November, and run pre-monsoon ward drills.",
                "image_detail": "Corridor routing map schematic highlighting high-ground ambulance routes bypassing low-elevation cells.",
            },
        ],
        "research_basis": [
            {
                "source": "NDMA Guidelines on Management of Urban Flooding (2010 / 2021 updates)",
                "finding": "Mandates pre-monsoon critical-infrastructure audits, pump pre-positioning, and early-warning thresholds tied to local rain gauges.",
            },
            {
                "source": "KSNDMC Bengaluru Urban Flood Early Warning System",
                "finding": "Shows ward-level telemetry coupled with pre-staged dewatering reduces waterlogging duration in dense residential pockets.",
            },
        ],
    },
    "flood_retention_buffers": {
        "title": "Cloudburst Retention Ponds & Detention Buffers",
        "diagram_key": "retention_basin",
        "expected_impact": "Absorbs extreme P99 storm pulses (>=60 mm/day) before downstream drains surcharge.",
        "steps": [
            {
                "step": 1,
                "phase": "Catchment Storage Sizing",
                "detail": "Size detention volume for the 1-in-10 to 1-in-25 year 24-hour storm using local P99 rainfall depth and impervious runoff coefficient.",
                "image_detail": "Hydrograph comparison: sharp unbuffered peak vs. attenuated outflow curve from detention storage.",
            },
            {
                "step": 2,
                "phase": "Multi-Use Detention Parks & Underground Tanks",
                "detail": "Retrofit low-lying parks or public grounds as sunken detention basins (0.8–1.5 m depth) with controlled orifice outfalls; use modular underground crates in ultra-dense wards.",
                "image_detail": "Sunken park detention cross-section: dry-weather playfield, 1.2 m flood-storage bench, and throttled weir outlet.",
            },
            {
                "step": 3,
                "phase": "Overflow Weir & Post-Storm Drawdown",
                "detail": "Install emergency spillway weirs and ensure complete drawdown within 24–36 hours to prevent vector breeding.",
                "image_detail": "Outlet control structure showing low-flow orifice, 24-hr drawdown pipe, and emergency concrete spillway.",
            },
        ],
        "research_basis": [
            {
                "source": "IPCC AR6 WGI & WGII — Extreme Precipitation & Urban Hydrology",
                "finding": "Short-duration extreme rainfall events are intensifying, requiring distributed detention storage rather than pipe enlargement alone.",
            },
            {
                "source": "IISc Bengaluru — Urban Flood Modelling & Lake Storage Studies",
                "finding": "Restoring distributed lake and sunken-park detention capacity substantially lowers downstream rajakaluve peak stage.",
            },
        ],
    },
    "heat_urban_canopy": {
        "title": "Avenue Tree Canopy, Pocket Parks & Shaded Corridors",
        "diagram_key": "urban_canopy",
        "expected_impact": "Lowers daytime Land Surface Temperature by 2–5°C and pedestrian radiant heat load.",
        "steps": [
            {
                "step": 1,
                "phase": "Canopy Gap & Street-Orientation Audit",
                "detail": "Prioritise east–west arterial footpaths and bus corridors with NDVI < 0.25 for continuous shade-tree planting.",
                "image_detail": "Street canyon thermal profile comparing unshaded asphalt (52°C) vs. 40% canopy-shaded pavement (34°C).",
            },
            {
                "step": 2,
                "phase": "Native Broad-Canopy Planting & Tree Pits",
                "detail": "Excavate 1.5 m × 1.5 m × 1.2 m structural-soil tree pits with permeable grates; plant native shade species (Pongamia, Rain Tree, Neem, Jamun) at 8–10 m spacing.",
                "image_detail": "Tree-pit engineering detail: 1.5 m permeable tree grate, structural soil cell, root barrier, and drip-irrigation ring.",
            },
            {
                "step": 3,
                "phase": "Micro-Pocket Parks & Treated-Water Irrigation",
                "detail": "Convert vacant corner plots into vegetated pocket parks and irrigate saplings using tertiary-treated greywater during dry summer months (March–May).",
                "image_detail": "Pocket park layout showing layered canopy, permeable gravel path, and shaded seating.",
            },
        ],
        "research_basis": [
            {
                "source": "IISc Bengaluru (Ramachandra et al.) — Urbanization & Land Surface Temperature in Bengaluru",
                "finding": "Documents a 2–5°C LST cooling effect in vegetated corridors and lake-buffered neighbourhoods compared to dense impervious zones.",
            },
            {
                "source": "IPCC AR6 WGII, Chapter 6 — Urban Green Infrastructure for Heat Mitigation",
                "finding": "High-confidence evidence that urban tree canopy reduces daytime air and surface temperatures via shading and evapotranspiration.",
            },
        ],
    },
    "heat_cool_roofs": {
        "title": "Cool-Roof Reflective Coatings & High-Albedo Streets",
        "diagram_key": "cool_roof_albedo",
        "expected_impact": "Reduces roof surface temperature by 10–20°C and indoor non-AC temperatures by 2–4°C.",
        "steps": [
            {
                "step": 1,
                "phase": "Target Industrial Sheds & Low-Rise Roofs",
                "detail": "Audit metal/asbestos/concrete roofs in industrial and dense commercial clusters (e.g., Peenya, Whitefield, Chickpet) for structural soundness and waterproofing.",
                "image_detail": "Thermal comparison diagram: dark concrete/metal roof (65°C, albedo 0.15) vs. cool-coated roof (38°C, albedo 0.75).",
            },
            {
                "step": 2,
                "phase": "Surface Prep & High-SRI Coating Application",
                "detail": "Power-wash roof, seal cracks with elastomeric primer, and apply 2 coats of white acrylic/elastomeric cool-roof paint (Solar Reflectance Index SRI >= 78).",
                "image_detail": "Roof coating layer stack: cleaned RCC/metal deck -> crack-sealant primer -> 2× high-SRI reflective topcoat (300 µm).",
            },
            {
                "step": 3,
                "phase": "High-Albedo Pavements & Annual Maintenance",
                "detail": "Use light-aggregate/high-albedo concrete overlays on parking aprons and schedule annual pre-summer roof washing to preserve reflectivity.",
                "image_detail": "Solar radiation reflection schematic showing 75–85% shortwave reflectance and reduced sensible heat flux.",
            },
        ],
        "research_basis": [
            {
                "source": "NRDC / IIPH-Gandhinagar / NDMA — Cool Roofs for Heat Resilience in Indian Cities",
                "finding": "Field trials across Indian cities show cool-roof coatings lower indoor peak temperatures by 2–4°C in low-income and industrial buildings.",
            },
            {
                "source": "BBMP / WRI India — Bengaluru Climate Action Plan (Heat & Buildings)",
                "finding": "Recommends cool-roof mandates for commercial, industrial, and public buildings in high-LST clusters.",
            },
        ],
    },
    "heat_cooling_centres": {
        "title": "Public Cooling Centres, Shaded Transit & Heat Advisories",
        "diagram_key": "cooling_centre",
        "expected_impact": "Protects outdoor workers, commuters, schoolchildren, and elderly residents during >=35°C heatwaves.",
        "steps": [
            {
                "step": 1,
                "phase": "Heat-Health Hotspot & Facility Mapping",
                "detail": "Designate air-conditioned or passively cooled public halls, metro concourses, and PHCs within 500 m walking radius of dense residential/labour hubs.",
                "image_detail": "500 m walkability catchment schematic linking transit stops, markets, and public cooling shelters.",
            },
            {
                "step": 2,
                "phase": "Shaded Bus Shelters, Mist & Drinking Water",
                "detail": "Install UV-blocking double-roof bus shelters, potable water kiosks (ORS stations), and shaded rest zones for outdoor/gig workers.",
                "image_detail": "Shaded transit stop detail: double-skin ventilated roof, potable water station, and seating out of direct solar arc.",
            },
            {
                "step": 3,
                "phase": "IMD/KSNDMC Heat Action Plan Alerts",
                "detail": "Trigger colour-coded advisories when Tmax >= 35°C / heat-index threshold is crossed; shift outdoor municipal/construction work away from 12:00–15:30 IST.",
                "image_detail": "Heat Action Plan escalation workflow: Yellow (>=35°C) -> Orange -> Red alert with school/work-hour adjustments.",
            },
        ],
        "research_basis": [
            {
                "source": "NDMA — National Guidelines for Preparation of Action Plan: Prevention and Management of Heat Wave",
                "finding": "Establishes early-warning thresholds, public cooling shelters, ORS water points, and adjusted outdoor work hours as core lifesaving measures.",
            },
            {
                "source": "WHO / WMO — Heat-Health Warning Systems Guidance",
                "finding": "Demonstrates that accessible cooling centres and targeted alerts markedly reduce heat-stroke morbidity in vulnerable populations.",
            },
        ],
    },
    "multihazard_bgi": {
        "title": "Integrated Blue-Green Infrastructure (Lake Rejuvenation + Urban Forestry)",
        "diagram_key": "blue_green_infra",
        "expected_impact": "Delivers dual co-benefits: attenuates flood peaks while creating 2–4°C downwind evaporative cooling.",
        "steps": [
            {
                "step": 1,
                "phase": "Sewage Diversion & Constructed Wetlands",
                "detail": "Intercept dry-weather sewage inflows via peripheral diversion lines and route storm inflow through reed-bed constructed wetlands before entering the lake.",
                "image_detail": "Lake-inlet treatment train: diversion weir -> silt trap -> reed-bed wetland -> main lake storage basin.",
            },
            {
                "step": 2,
                "phase": "Lake Desilting & Flood-Storage Restoration",
                "detail": "Re-profile lake bathymetry to create shallow biodiversity margins and deeper flood-detention zones, reconnecting upstream/downstream rajakaluve links.",
                "image_detail": "Lake cross-section: shallow littoral wetland shelf, deep central detention zone, and controlled spillway.",
            },
            {
                "step": 3,
                "phase": "Riparian Urban Forest & Permeable Promenade",
                "detail": "Plant a multi-tier native riparian forest ring around the lake perimeter paired with permeable walking trails for neighbourhood cooling.",
                "image_detail": "Plan view of integrated BGI corridor: lake storage + wetland edge + shaded urban forest ring.",
            },
        ],
        "research_basis": [
            {
                "source": "IPCC AR6 WGII — Cross-Chapter Paper on Cities & Nature-Based Solutions (2022)",
                "finding": "Blue-Green Infrastructure provides synergistic flood attenuation and urban cooling co-benefits when planned at watershed scale.",
            },
            {
                "source": "BBMP / WRI India — BCAP Integrated Water & Urban Greening Strategy",
                "finding": "Highlights lake-chain restoration + urban forestry as the highest-leverage intervention for Bengaluru's compound flood-heat corridors.",
            },
        ],
    },
    "baseline_stewardship": {
        "title": "Green/Blue Buffer Stewardship & Land-Use Monitoring",
        "diagram_key": "stewardship_monitor",
        "expected_impact": "Prevents future imperviousness creep and preserves natural infiltration and canopy cooling.",
        "steps": [
            {
                "step": 1,
                "phase": "Annual NDVI & Imperviousness Tracking",
                "detail": "Monitor satellite NDVI and building-footprint growth annually to catch early vegetation loss or drain encroachment.",
                "image_detail": "Monitoring cycle diagram: annual Sentinel/OSM update -> threshold check -> zoning enforcement.",
            },
            {
                "step": 2,
                "phase": "Preserve Existing Parks, Lakes & Tree Cover",
                "detail": "Maintain routine drain grate cleaning, protect existing avenue trees during utility trenching, and enforce permeable setbacks on new plots.",
                "image_detail": "Plot-level setback schematic showing 20% minimum permeable open space requirement.",
            },
        ],
        "research_basis": [
            {
                "source": "BBMP / WRI India — Bengaluru Climate Action & Resilience Plan (BCAP, 2023)",
                "finding": "Preventing conversion of remaining permeable open space in moderate/lower-risk peripheral wards avoids locking in future flood and heat hotspots.",
            },
        ],
    },
}


def _build_rec(key: str, trigger: str, action: str) -> Dict[str, Any]:
    pb = INTERVENTION_PLAYBOOKS[key]
    return {
        "id": key,
        "title": pb["title"],
        "trigger": trigger,
        "action": action,
        "diagram_key": pb["diagram_key"],
        "expected_impact": pb["expected_impact"],
        "steps": pb["steps"],
        "research_basis": pb["research_basis"],
    }


def explain_location_risk(row: pd.Series, hazard: str = "flood") -> Dict[str, Any]:
    """Return top contributing indicators, plain-English explanation, and research-backed interventions."""
    if hazard == "flood":
        labels = FLOOD_INDICATOR_LABELS
        score = float(row["flood_R"])
        h_val, e_val, v_val = float(row["flood_H"]), float(row["flood_E"]), float(row["flood_V"])
        cat = str(row["flood_category"])
    else:
        labels = HEAT_INDICATOR_LABELS
        score = float(row["heat_R"])
        h_val, e_val, v_val = float(row["heat_H"]), float(row["heat_E"]), float(row["heat_V"])
        cat = str(row["heat_category"])

    contrib = [
        {"indicator": k, "label": desc, "score": round(float(row[k]), 1)}
        for k, desc in labels.items()
        if k in row
    ]
    contrib.sort(key=lambda x: x["score"], reverse=True)
    top_factors = contrib[:4]

    top_names = ", ".join(f["label"].lower() for f in top_factors[:3])
    explanation = (
        f"{row['cell_name']} receives a {cat} {hazard} screening score ({score:.1f}/100; "
        f"H={h_val:.1f}, E={e_val:.1f}, V={v_val:.1f}), primarily driven by {top_names}."
    )

    recommendations: List[Dict[str, Any]] = []

    if hazard == "flood":
        if row.get("f_ind_topo_depression", 0) >= 55 or row.get("f_ind_low_elevation", 0) >= 60:
            recommendations.append(
                _build_rec(
                    "flood_rajakaluve_desilting",
                    f"Low-lying terrain / topographic depression (H-terrain={max(row.get('f_ind_topo_depression', 0), row.get('f_ind_low_elevation', 0)):.0f}/100)",
                    "Desilt rajakaluves, clear culvert bottlenecks, and protect lake-chain floodplains.",
                )
            )
        if row.get("f_ind_impervious", 0) >= 60 or row.get("f_ind_low_ndvi", 0) >= 60:
            recommendations.append(
                _build_rec(
                    "flood_permeable_bioswales",
                    f"High impervious surface ({row.get('impervious_pct', 0):.0f}%) & low permeable cover",
                    "Install curb-cut roadside bioswales, permeable pavers, and rain gardens.",
                )
            )
        if row.get("f_ind_pop_density", 0) >= 60 or row.get("f_ind_critical_infra", 0) >= 50:
            recommendations.append(
                _build_rec(
                    "flood_emergency_readiness",
                    f"High population ({int(row.get('estimated_population', 0)):,}) & critical infrastructure exposure",
                    "Stage dewatering pumps, elevate facility panels, and secure hospital/school access.",
                )
            )
        if row.get("f_ind_extreme_rain", 0) >= 60:
            recommendations.append(
                _build_rec(
                    "flood_retention_buffers",
                    f"Elevated extreme rainfall intensity (P99={row.get('extreme_rain_p99_mm', 0):.1f} mm/day)",
                    "Build sunken-park detention basins and storm-pulse retention buffers.",
                )
            )
    else:
        if row.get("h_ind_lst_summer", 0) >= 60 or row.get("h_ind_low_ndvi", 0) >= 60:
            recommendations.append(
                _build_rec(
                    "heat_urban_canopy",
                    f"Elevated surface heat (LST proxy={row.get('lst_summer_mean_c', 0):.1f}°C) & low vegetation (NDVI={row.get('ndvi_proxy', 0):.2f})",
                    "Expand avenue tree canopy, structural tree pits, and shaded pedestrian corridors.",
                )
            )
        if row.get("h_ind_impervious", 0) >= 60 or row.get("h_ind_built_hub", 0) >= 55:
            recommendations.append(
                _build_rec(
                    "heat_cool_roofs",
                    f"Dense built-up / impervious surfaces ({row.get('impervious_pct', 0):.0f}%)",
                    "Apply high-SRI cool-roof reflective coatings on industrial/commercial roofs and streets.",
                )
            )
        if row.get("h_ind_pop_density", 0) >= 60 or row.get("h_ind_critical_infra", 0) >= 50:
            recommendations.append(
                _build_rec(
                    "heat_cooling_centres",
                    f"High exposed population ({int(row.get('estimated_population', 0)):,}) & vulnerable facilities",
                    "Operate public cooling centres, shaded transit stops, and Heat Action Plan alerts.",
                )
            )

    if float(row.get("flood_R", 0)) >= 50 and float(row.get("heat_R", 0)) >= 50:
        recommendations.append(
            _build_rec(
                "multihazard_bgi",
                f"Overlapping multi-hazard hotspot (Flood={row['flood_R']:.1f}, Heat={row['heat_R']:.1f})",
                "Deploy integrated Blue-Green Infrastructure (lake rejuvenation + urban forestry).",
            )
        )

    if not recommendations:
        recommendations.append(
            _build_rec(
                "baseline_stewardship",
                "Lower baseline screening score",
                "Maintain green/blue buffers and monitor land-use change to prevent risk escalation.",
            )
        )

    return {
        "cell_id": row["cell_id"],
        "cell_name": row["cell_name"],
        "hazard": hazard,
        "score": score,
        "category": cat,
        "H": h_val,
        "E": e_val,
        "V": v_val,
        "top_factors": top_factors,
        "all_indicators": contrib,
        "explanation": explanation,
        "recommendations": recommendations,
    }
