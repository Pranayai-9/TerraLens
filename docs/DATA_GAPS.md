# Bellandur–Mahadevapura missing-data matrix

Coverage refers to evidence available in the repository. The two legacy cells in the readiness assessment are a location probe. The upstream hydrological area remains undelineated. [Pilot coverage check](PILOT_DATA_READINESS.md)

| Class | Local evidence | Gap and consequence | Minimum evidence to close |
| --- | --- | --- | --- |
| A · Climate | City-centre daily series, 16 spatial climate summaries, remote indices | No pilot rainfall time series or issue-time forecast archive. Daily and multi-year aggregates lack event timing and local rainfall support. | Timestamped rainfall accumulations with interval, footprint, missing periods and availability lag. For forecast experiments, preserve what was available on the issue date. |
| B · Terrain | 400 elevation samples, eight in the proxy cells | No native raster, vertical datum or hydro-conditioned derivatives. Point samples cannot delineate drainage. | Licensed DEM covering upstream area, known CRS/datum/resolution, void map and documented conditioning and outlet checks. |
| C · Hydrology | OSM water and other centroids. One tagged drain in the entire file and none in the two proxy cells. | Channel links, culverts, lake outlines, field-verified outlets, capacity and condition are absent. | Dated vector network with nodes/crossings and water-body polygons. Verify outlets and retain measured capacity attributes independently where available. |
| D · Land cover | OSM land-use centres and modelled imperviousness | No areal, dated classified land-cover data. Counts cannot support fractional cover. | A licensed classified raster or polygons with native resolution, classes, acquisition and validity mask. |
| E · Vegetation | Park centres and computed NDVI field | No satellite or field vegetation observations. | Quality-masked NDVI or input reflectance with band support, dates and cloud mask. |
| F · Population | Core-distance/OSM estimates | No local source population raster, census polygons or verified allocation. Exposure estimates have unsupported local precision. | Licensed dated counts or raster, denominators and a mass-conserving mapping to pilot units. |
| G · Infrastructure | Point/centre hospitals and schools, no highway tags, central-only building polygons | Missing pilot building footprints, road lines and an independently checked critical facility inventory. | Dated polygons/lines and facility locations with stable IDs, explicit coverage and optional height source. |
| H · Historical floods | BCAP/KSNDMC aggregate context and anchors | No georeferenced event outcomes, observation windows or surveyed absence. No independent flood-event fit or validation. | Dated waterlogging or inundation records with uncertainty, survey footprint and known observed absence. Keep distinct events grouped. |
| I · Historical thermal | City air-temperature series from configured reanalysis and synthetic LST | No quality-screened pilot LST scenes or independent air temperature history. | Dated native-resolution LST and QA masks for surface targets. Independent calibrated air temperature/RH for near-surface targets. |
| J · Environmental measurements | No local raw station/field series | Local rainfall, water level and thermal sensing readiness is unknown. | Authorized exports with station coordinates, accuracy, measurement height/datum, units, timing, calibration and quality flags. |

## Dependencies

1. Confirm licence, delivery and source support for the DEM, drainage and identified outlets to establish the pilot and the upstream analysis boundary.
2. Record the actual time and coverage of empirical observations. Reserve independent events or periods before outcome-informed grid choice. Compare 100, 250 and 500 m and subcatchment products only against the support the acquired sources can substantiate.
3. Establish terrain and network geometry before hydrological derivatives. Establish dated land cover and population coverage before exposure summaries. Permit descriptive pilot layers as individual evidence clears review.
4. Require independent target observations before pilot predictive evaluation, and consequence observations before empirical impact fitting. Record source availability time and preserve unknown outcomes outside surveyed support. [Architecture and evidence gates](ARCHITECTURE_V3.md) · [Data manifest requirements](DATA_ARCHITECTURE.md)
