********************************************************************************
* config.do  --  EDIT THE THREE PATHS BELOW, then run 00_master.do
*
* This is the ONLY file a replicator must edit. It sets three global macros that
* every do-file in this package uses in place of hard-coded absolute paths.
*
* HOW TO RUN THE PACKAGE:
*   1. Edit $root below to the folder that contains this "code" folder together
*      with the project data folders (4. cleandata/, 2. log/, 5. output/,
*      00. rawdata/, 3. temp/, 6. paper/). PODES/Susenas panels must be built
*      first (Tier A) or obtained per README / DATA_AVAILABILITY.md.
*   2. In Stata, change directory into this "code" folder.
*   3. Run:  do 00_master.do
*
* $GIS_PYTHON and $GISENV are only needed for Tier A (GIS raster joins). Leave
* them as-is if you run Tier B analysis on an already-built panel.
********************************************************************************

global root       "/Users/billytulungen/PhD Project/2. paper 1"   // <-- EDIT: project root
global GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"       // <-- EDIT (Tier A only): python in GIS env
global GISENV     "/Users/billytulungen/gis-env/bin/activate"      // <-- EDIT (Tier A only): GIS venv activate script

* Tier-A GIS scripts (code/gis/*.py, code/*.R) read their paths from environment
* variables with a fallback default written into each script. To run Tier A on a
* different machine, either edit the fallback at the top of each GIS script, or
* export these before launching Stata:
*     export PROJECT_ROOT="/path/to/2. paper 1"   (project root)
*     export SHAKEMAP_ROOT="/path/to/ShakeMap rasters"
*     export KRB_ROOT="/path/to/KRB seismic-hazard vector"
