# Geospatial and Environmental Data Processing Workspace

This directory contains Jupyter notebooks and Python utilities for downloading, processing, analysing, and visualising environmental datasets for India and Antarctica. The workflows combine raster processing, geospatial vector analysis, NetCDF/HDF data, climate observations, biodiversity measurements, and map/report generation.

Most files were developed as analysis notebooks rather than as a single installable package. Paths in the notebooks are mostly absolute and are oriented toward the original workspace layout. Update those paths before running the workflows on another machine.

## Repository layout

```text
src/
├── *.ipynb                  # Data-download, processing, analysis, and map workflows
├── *.py                     # Bird media/PPT and QGIS utilities
├── Raw_Data/                # Source datasets, shapefiles, NetCDF, CSV, XLSX, and HDF data
├── Outputs/                 # Generated rasters, mosaics, GeoPackages, maps, presentations, and media
├── Docs/                    # Intern-panel reference documents and panel images
└── README.md
```

| Directory | Purpose |
|---|---|
| `Raw_Data/DATA_SPEI_DroughtAtlas/` | SPEI drought data and India administrative boundaries |
| `Raw_Data/Pesticides Data/` | Pesticide measurements and spreadsheet metadata |
| `Raw_Data/Iucn_Rasters/` | Biodiversity/raster source data |
| `Raw_Data/Heavy_metal/` | Heavy-metal/environmental source data |
| `Raw_Data/river-plastic-ranking-raw-data/` | River plastic ranking, HydroRIVERS, waste, and VIIRS source data |
| `Outputs/Vector/` | Administrative boundaries and reusable vector datasets |
| `Outputs/MSA/` | Mean Species Abundance rasters and district/state analysis |
| `Outputs/SPEI_*` | SPEI processing, classified rasters, and annual/monthly statistics |
| `Outputs/Antartica_data/` | Antarctic, Southern Ocean, sea-ice, whale, and species-distribution outputs |
| `Outputs/Indian_Birds/`, `Outputs/Non_Indian_Birds/` | Downloaded bird photos, calls, and source metadata |
| `Outputs/India_Carbon_Monoxide/`, `Outputs/World_Carbon_Monoxide/` | Carbon-monoxide rasters and VRT mosaics |
| `Outputs/pesticides_processed/` | Pesticide point, district, and contamination results |
| `Outputs/Tehsil_Statistics/` | Annual and monthly SPEI tehsil-level statistics |
| `Docs/Intern_panels/` | Exported intern-panel reference images |

## Environment

A typical environment needs:

- Python 3
- Jupyter/JupyterLab
- GDAL/OSGeo
- Earth science and geospatial packages: `earthaccess`, `xarray`, `rioxarray`, `netCDF4`, `h5py`, `numpy`, `pandas`, `geopandas`, `shapely`, `rasterio`, `rasterstats`
- Mapping and plotting: `matplotlib`, `contextily`, `folium`
- Network/download tools: `requests`, `beautifulsoup4`, `tqdm`, `copernicusmarine`, `cdsapi`
- Presentation/media tools: `python-pptx`, `Pillow`, `librosa`
- Optional services: NASA Earthdata, NSIDC, CDS, Copernicus Marine, Xeno-canto, and Wikimedia Commons credentials/API access

Example setup:

```bash
python -m venv .venv
source .venv/bin/activate
pip install jupyter pandas numpy matplotlib geopandas shapely rasterio rioxarray rasterstats \
  xarray netCDF4 h5py earthaccess requests beautifulsoup4 tqdm python-pptx pillow
```

Install GDAL separately if it is not available through your OS package manager or Python environment. QGIS/PyQGIS is required only for [`rotate_globe.py`](rotate_globe.py).

## Code catalog

### Atmospheric, greenhouse gas, and aerosol workflows

| File | Description |
|---|---|
| [`Aerosol_data_dl.ipynb`](Aerosol_data_dl.ipynb) | Downloads aerosol/HDF products with `earthaccess`, extracts relevant subdatasets, clips or mosaics rasters, and prepares World/India aerosol outputs. |
| [`Aerosol_mean.ipynb`](Aerosol_mean.ipynb) | Reads aerosol rasters and calculates annual or multi-year mean composites. |
| [`Aerosol_processing.ipynb`](Aerosol_processing.ipynb) | Processes downloaded aerosol NetCDF/raster data and exports cleaned or clipped outputs. |
| [`Canrobon_monoxide_data_dl.ipynb`](Canrobon_monoxide_data_dl.ipynb) | Downloads and processes MOPITT carbon-monoxide HDF/HE5 data, extracts grid fields, converts them to rasters, and builds VRT mosaics. |
| [`Carbon_dioxide_dl.ipynb`](Carbon_dioxide_dl.ipynb) | Downloads NASA OCO-2/GEOS monthly CO2 NetCDF products and inspects or prepares them for further analysis. |
| [`Co2_processing.ipynb`](Co2_processing.ipynb) | Processes CO2 NetCDF/raster inputs and creates derived products or regional mosaics. |
| [`methane_data_dl.ipynb`](methane_data_dl.ipynb) | Downloads methane data through the Copernicus Climate Data Store API. |
| [`methane_processing.ipynb`](methane_processing.ipynb) | Reads methane HDF/NetCDF files, inspects scientific datasets, converts grids to GeoTIFF/raster formats, and clips or mosaics outputs. |
| [`Dem_data_dl.ipynb`](Dem_data_dl.ipynb) | Downloads ASTER DEM HGT/HDF tiles, merges tiles, builds GDAL VRTs, and creates India DEM mosaics. |

### Land cover, Earth observation, and raster utilities

| File | Description |
|---|---|
| [`lulc_data_dl_2002.ipynb`](lulc_data_dl_2002.ipynb) | Downloads older 2002 MODIS land-cover-era products and prepares source rasters. |
| [`lulc_Data_dl_high_res.ipynb`](lulc_Data_dl_high_res.ipynb) | Searches and downloads higher-resolution/modern Earthdata land-cover assets. |
| [`lulc_data_2002_processing.ipynb`](lulc_data_2002_processing.ipynb) | Processes 2002 LULC imagery and associated metadata. |
| [`lulc_classification.ipynb`](lulc_classification.ipynb) | Reclassifies LULC rasters into application-specific classes and inspects/removes unwanted NoData or class values. |
| [`Lulc_data_processing.ipynb`](Lulc_data_processing.ipynb) | Processes general LULC NetCDF/HDF inputs, reprojects or clips rasters, and prepares region-specific outputs. |
| [`lulc_mosaic.ipynb`](lulc_mosaic.ipynb) | Builds mosaics and VRTs from multiple LULC raster tiles, with spatial and CRS handling. |
| [`raster_cliping.ipynb`](raster_cliping.ipynb) | Clips rasters to administrative vector boundaries. |
| [`crs_covertion.ipynb`](crs_covertion.ipynb) | Converts raster/vector or file CRS values using GDAL command-line tools. |
| [`base_map.ipynb`](base_map.ipynb) | Builds base-map layers or combines administrative boundaries with selected thematic data. |

### SPEI drought analysis

| File | Description |
|---|---|
| [`spei_inspection.ipynb`](spei_inspection.ipynb) | Inspects gridded SPEI files and converts annual/monthly NetCDF datasets into processing-ready outputs. |
| [`spei_classification.ipynb`](spei_classification.ipynb) | Classifies SPEI values into drought categories and writes classified rasters. |
| [`spei_analysis.ipynb`](spei_analysis.ipynb) | Calculates zonal statistics for annual and monthly SPEI by tehsil/subdistrict boundaries. |
| [`spei_annual_and_monthly_frequency.ipynb`](spei_annual_and_monthly_frequency.ipynb) | Summarises drought frequency and class statistics from annual/monthly SPEI tables. |

### Ocean, Antarctic, and Southern Ocean data

| File | Description |
|---|---|
| [`ocean_acid_data_dl.ipynb`](ocean_acid_data_dl.ipynb) | Downloads ocean-acidity datasets with `copernicusmarine`. |
| [`Ocean_acidification_processing.ipynb`](Ocean_acidification_processing.ipynb) | Processes pH/ocean-acidification NetCDF data and exports raster products. |
| [`Anatartica_data_download.ipynb`](Anatartica_data_download.ipynb) | General Antarctic data downloader for NSIDC-style datasets and BAS/Antarctic portal pages. |
| [`Antartical_dl.ipynb`](Antartical_dl.ipynb) | Searches/downlods Antarctic Earthdata datasets and prepares outputs. |
| [`Antartic_data_processing1.ipynb`](Antartic_data_processing1.ipynb) | Inspects HDF products and exports Antarctic variables as rasters with geographic or polar metadata. |
| [`Antartic_data_whale.ipynb`](Antartic_data_whale.ipynb) | Loads and begins processing Antarctic whale occurrence data. |
| [`Anatrtica_obis.ipynb`](Anatrtica_obis.ipynb) | Downloads OBIS species-distribution products, masks rasters to Antarctica, and reprojection/merges them. |
| [`sea_ice_Data.ipynb`](sea_ice_Data.ipynb) | Downloads and processes NSIDC sea-ice daily/monthly data and GeoTIFF anomaly series. |

### Biodiversity, species, and ecological indicators

| File | Description |
|---|---|
| [`Species_richness_point_desity.ipynb`](Species_richness_point_desity.ipynb) | Converts species-richness records into point GeoPackages and density-oriented layers. |
| [`bio_divesity_abundunce.ipynb`](bio_divesity_abundunce.ipynb) | Analyses PREDICTS biodiversity-abundance data and taxonomic groups. |
| [`bio_divesity_index_processing.ipynb`](bio_divesity_index_processing.ipynb) | Processes biodiversity-richness raster data and derives indexed outputs. |
| [`mean_msa_density_points.ipynb`](mean_msa_density_points.ipynb) | Creates point-density data from mean species-abundance/district statistics. |
| [`Zonal_stats_state.ipynb`](Zonal_stats_state.ipynb) | Computes state-level zonal statistics for MSA/species-richness rasters. |
| [`zonal_stats_MSA.ipynb`](zonal_stats_MSA.ipynb) | Computes district/state MSA statistics and generates summary GeoPackages. |

### PFAS, pesticides, nitrogen, and contaminants

| File | Description |
|---|---|
| [`Pfas.ipynb`](Pfas.ipynb) | Inspects PFAS measurement data and creates data summaries/maps. |
| [`pfas_processing.ipynb`](pfas_processing.ipynb) | Processes PFAS measurements and converts point data into geospatial products. |
| [`pesticides_dp.ipynb`](pesticides_dp.ipynb) | Filters Indian pesticide records and geocodes or adds coordinates to point data. |
| [`Pesticides_maping.ipynb`](Pesticides_maping.ipynb) | Converts pesticide records to GeoDataFrames, classifies contamination, and maps contaminated districts. |
| [`India_Pesticides_District_Contamination.ipynb`](India_Pesticides_District_Contamination.ipynb) | Creates district-level pesticide contamination maps, GeoPackages, and diagnostic summaries for India. |

### Intern location and map management

| File | Description |
|---|---|
| [`Intern_data.ipynb`](Intern_data.ipynb) | Cleans/joins intern state-location data and exports combined CSV/GIS outputs. |
| [`Intern_data_FOL.ipynb`](Intern_data_FOL.ipynb) | Processes FOL intern location/member information and exports data. |
| [`Intern_location_grouping.ipynb`](Intern_location_grouping.ipynb) | Groups Cool/FOL intern locations and creates updated location tables. |
| [`Intern_map_segregation.ipynb`](Intern_map_segregation.ipynb) | Segregates intern map folders by year, intern, or location criteria. |
| [`Intern_map_sorting.ipynb`](Intern_map_sorting.ipynb) | Sorts and reorganises map files from the intern workflow. |
| [`Inter_map_Folder_wise_upload.ipynb`](Inter_map_Folder_wise_upload.ipynb) | Organises folder-wise intern uploads and normalises map filenames. |
| [`intern_map_dir.ipynb`](intern_map_dir.ipynb) | Creates directory structures for intern maps. |
| [`intern_state_maps.ipynb`](intern_state_maps.ipynb) | Parses intern locations, intersects them with state boundaries, and creates state-level map outputs. |
| [`canva_layout.ipynb`](canva_layout.ipynb) | Builds presentation layouts and places generated nitrogen/phosphorus or intern map panels into slides. |

### Bird media and presentation utilities

| File | Description |
|---|---|
| [`download_birds.py`](download_birds.py) | Downloads Indian and non-Indian bird recordings from Xeno-canto and images/credits from Wikimedia Commons; writes bird folders and metadata. |
| [`Birds_ppt.py`](Birds_ppt.py) | Builds `Indian_Birds.pptx` and `Non_Indian_Birds.pptx`, with one slide per species and embedded/clickable bird calls. |
| [`rotate_globe.py`](rotate_globe.py) | QGIS/PyQGIS utility that creates an azimuthal-equidistant globe-like map view and supports pole, longitude, rotation, and extent settings. |

## Typical workflows

### 1. Download scientific rasters

Run the relevant download notebook for the dataset:

- Aerosol: [`Aerosol_data_dl.ipynb`](Aerosol_data_dl.ipynb)
- Carbon monoxide: [`Canrobon_monoxide_data_dl.ipynb`](Canrobon_monoxide_data_dl.ipynb)
- CO2: [`Carbon_dioxide_dl.ipynb`](Carbon_dioxide_dl.ipynb)
- Methane: [`methane_data_dl.ipynb`](methane_data_dl.ipynb)
- DEM: [`Dem_data_dl.ipynb`](Dem_data_dl.ipynb)
- LULC 2002: [`lulc_data_dl_2002.ipynb`](lulc_data_dl_2002.ipynb)
- Ocean acidification: [`ocean_acid_data_dl.ipynb`](ocean_acid_data_dl.ipynb)
- Antarctic: [`Anatartica_data_download.ipynb`](Anatartica_data_download.ipynb), [`Antartical_dl.ipynb`](Antartical_dl.ipynb), [`sea_ice_Data.ipynb`](sea_ice_Data.ipynb)

Authenticate only in the notebooks that call protected services. Avoid committing credentials, Earthdata cookies, or API keys.

### 2. Process and clip data

Use the corresponding `*_processing.ipynb` notebook, then:

- [`raster_cliping.ipynb`](raster_cliping.ipynb) for an administrative boundary clip
- [`lulc_mosaic.ipynb`](lulc_mosaic.ipynb) or [`lulc_classification.ipynb`](lulc_classification.ipynb) for LULC
- [`spei_inspection.ipynb`](spei_inspection.ipynb) → [`spei_classification.ipynb`](spei_classification.ipynb) → [`spei_analysis.ipynb`](spei_analysis.ipynb) for drought analysis
- [`Pesticides_maping.ipynb`](Pesticides_maping.ipynb) → [`India_Pesticides_District_Contamination.ipynb`](India_Pesticides_District_Contamination.ipynb) for district contamination maps

### 3. Generate spatial summaries

- MSA and species richness: [`zonal_stats_MSA.ipynb`](zonal_stats_MSA.ipynb), [`Zonal_stats_state.ipynb`](Zonal_stats_state.ipynb)
- Biodiversity point density: [`Species_richness_point_desity.ipynb`](Species_richness_point_desity.ipynb), [`mean_msa_density_points.ipynb`](mean_msa_density_points.ipynb)
- Antarctic species: [`Anatrtica_obis.ipynb`](Anatrtica_obis.ipynb)

### 4. Generate presentations

```bash
python download_birds.py
python Birds_ppt.py
```

The bird scripts default to `/home/ajai-krishna/work/raghav/Data/src/Outputs`. Pass an alternate output root to `Birds_ppt.py` or update `OUT_DIR` in `download_birds.py`.

## Generated documentation and third-party notebooks

`Outputs/Antartica_data/` contains downloaded datasets and generated/third-party species-distribution packages. Each of the two MPAtlas/OBIS package copies includes:

- `notebooks/access_sdm_aws.ipynb`
- `notebooks/access_sdm_aws_python.ipynb`
- `notebooks/explore_stac_catalogue.ipynb`
- `notebooks/explore_stac_catalogue_python.ipynb`

These are read-only examples bundled with downloaded species-distribution assets. The first-party Antarctic workflow using these assets is [`Anatrtica_obis.ipynb`](Anatrtica_obis.ipynb).

## Data and path conventions

- Many notebooks define `base_path`, `raw_path`, `output_path`, or a hard-coded absolute `Path` near the top of the file.
- GeoPackages are commonly stored under `Outputs/*.gpkg`, `Outputs/MSA_District_Statistics/`, or `Outputs/SR_State_Staistics/`.
- Raster outputs are generally GeoTIFF (`.tif`) or GDAL VRT (`.vrt`) files.
- Vector inputs often come from `Outputs/Vector/India_*_shp/` or `Raw_Data/DATA_SPEI_DroughtAtlas/Administrative-Boundaries_Shapefile/`.
- Notebook names retain occasional historical spelling variants such as `Antartica`, `Antartic`, `Pfas`, `biodivesity`, and `maping`; these names should be preserved when referring to existing files.
- Large source and output directories are workspace artifacts, not runtime dependencies required for every notebook.

## Recommended before running

1. Update absolute paths to match this checkout.
2. Confirm the required CRS and regional boundary shapefiles exist.
3. Install the packages imported by the selected notebook.
4. Add service credentials only through environment variables or the service's supported login flow.
5. Run from Jupyter or JupyterLab rather than executing notebooks blindly, because many workflows stop for manual review or metadata decisions.
6. Verify generated raster CRS, NoData values, bounds, and class definitions before publishing maps.
