"""Download the ERA5 data that build_city_normals.py needs.

Fetches monthly-mean 2 m temperature (t2m) and total precipitation (tp) from the
Copernicus Climate Data Store into one NetCDF file. The file is ignored by git
(*.nc in .gitignore), so it never gets committed.

One-time setup:
    1. Create a free account at https://cds.climate.copernicus.eu
    2. Accept the ERA5 licence on the dataset's download page
    3. Put your API key in ~/.cdsapirc (the CDS "API how-to" page shows the two lines)

Usage:
    python pipeline/download_era5.py                 # 1991-2020, full 0.25 deg grid
    python pipeline/download_era5.py --grid 0.5      # ~4x smaller file
    python pipeline/download_era5.py --start 1981 --end 2010

The request waits in the CDS queue before downloading; that can take anywhere
from minutes to a few hours. If interrupted, the finished file can also be
downloaded from your requests page on the CDS website.
"""

import argparse
from pathlib import Path

import cdsapi

DATASET = "reanalysis-era5-single-levels-monthly-means"
DEFAULT_DIR = Path(__file__).resolve().parent / "era5"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", type=int, default=1991)
    ap.add_argument("--end", type=int, default=2020)
    ap.add_argument("--grid", type=float, default=None, help="grid spacing in degrees, e.g. 0.5 (default: native 0.25)")
    ap.add_argument("--out", type=Path, default=None, help="output .nc path (default: pipeline/era5/...)")
    args = ap.parse_args()

    out = args.out or DEFAULT_DIR / f"era5_monthly_t2m_tp_{args.start}_{args.end}.nc"
    out.parent.mkdir(parents=True, exist_ok=True)

    request = {
        "product_type": ["monthly_averaged_reanalysis"],
        "variable": ["2m_temperature", "total_precipitation"],
        "year": [str(y) for y in range(args.start, args.end + 1)],
        "month": [f"{m:02d}" for m in range(1, 13)],
        "time": ["00:00"],
        "data_format": "netcdf",
        "download_format": "unarchived",
    }
    if args.grid:
        request["grid"] = [args.grid, args.grid]

    print(f"Requesting {DATASET}, {args.start}-{args.end}, grid {args.grid or 0.25} deg")
    print(f"Saving to {out}  (waits in the CDS queue first; leave it running)")
    cdsapi.Client().retrieve(DATASET, request, str(out))
    print(f"Done. Next:\n  python pipeline/build_city_normals.py {out} --start {args.start} --end {args.end}")


if __name__ == "__main__":
    main()
