# West Bay GIS asset migration

![West Bay GIS Infrastructure Data Migration Map](West_Bay_GIS_Migration.png)

**Mohammed Abdul Lateef** · ArcGIS Pro · ArcPy · File geodatabases · EPSG:2932

I migrated six road infrastructure layers while preserving **all 1,000 original GlobalID and Asset Tab ID pairs**. The central challenge was matching edited features back to their original records even when the incoming geodatabase assigned them different GlobalIDs.

![Final inventory of 1,100 assets with 600 updated, 400 unchanged and 100 new](inventory.svg)

[One-page case study](West_Bay_Migration_Case_Study.pdf) · [Technical report](West_Bay_Migration_Technical_Report.pdf) · [Python demo](demo.py) · [Tests](test_demo.py)

## How I matched the records

The submission contained 850 assets. For each of the 750 existing assets I matched the incoming `ASSET_TAB_ID` and checked that `ORIGINAL_GLOBALID` matched the target's native `GlobalID`. In-place updates retained the target identifier. The other 100 incoming assets received new target GlobalIDs.

| Decision | Assets | What changed |
|---|---:|---|
| Geometry only | 200 | Shape |
| Attributes only | 250 | One approved business field |
| Both | 150 | Shape and one business field |
| Skip | 150 | No change detected |
| Protect | 250 | Outside the submission |
| Insert | 100 | New asset and target GlobalID |

The 350 geometry edits and 400 attribute edits overlap on 150 records. That gives 600 distinct updated assets.

## A failed check that improved the migration

An early source insertion rolled back when a binary geometry comparison failed. I isolated one road in a temporary database. All 16 vertices matched, but the cursor returned a LineString while the geometry object encoded a single-member MultiLineString. Comparing `SHAPE@` geometry objects through their WKB properties on both sides resolved the mismatch without relaxing the coordinate tolerance. I tested all 100 inserts on a copy before retrying.

## Acceptance evidence

- I compared the committed target with the pre-migration backup, approved submission and successful dry run. All 1,000 identifier pairs matched and no original assets were lost.
- A separate failure test discarded 600 updates and 100 inserts before commit. All 1,000 original records matched the backup after recovery.
- All 165 road markings were within their assigned carriageways. All 4,400 domain checks passed. The 36 road point contacts were recorded separately from linear overlaps.
- All 48 archived evidence files matched their recorded checksums.

## Run the synthetic example

From this directory, run the following with Python 3.9 or newer. No ArcGIS installation or external packages are required.

```bash
python demo.py
python -m unittest -v
```

Expected final line from the demo

```text
1100 final assets | 1000 original ID pairs preserved
```

The example generates fresh UUIDs, simple XY points and one condition field in memory. It illustrates matching, change detection and collision handling. It does not execute ArcPy transactions or reproduce the full spatial audit. The five tests cover inventory and identity preservation, invalid references, duplicate submissions, unknown assets and repeated insertion.

## Scope and data

This personal project used simulated road assets and local file geodatabases in West Bay, Doha. Road references came from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via Geofabrik. The project did not involve an Oracle deployment. The repository includes aggregate results and synthetic examples only. The original databases and asset-level registers are excluded.
