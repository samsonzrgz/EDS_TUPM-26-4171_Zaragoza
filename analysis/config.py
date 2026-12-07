"""Dataset configuration. ENV-05 Heavy Metal Proxies - Ganga River Basin (PANGAEA)."""

CONFIG = {
    "topic_id": "ENV-05",
    "title": "Heavy Metal Proxies: Associations Between Dissolved Arsenic and "
             "pH, Electrical Conductivity and Temperature in the Downstream Ganga River",
    "student": "Zaragoza (TUPM-26-4171)",

    # ---- dataset ----
    "data_path": "data/raw/Ganga_Tab1.tab",
    "dataset_source": "Boral, S., Sen, I. S., Tripathi, A., Sharma, B., Dhar, S. (2020): Table 1 - river water samples, "
                      "Ganga basin. PANGAEA, https://doi.org/10.1594/PANGAEA.921892",
    "dataset_license": "CC BY 4.0",
    "is_demo_data": False,
    "file_sep": None,
    "strip_header_units": True,   # headers like "As [ug/l]" become "As"

    # ---- variables ----
    "metal": "As",
    "metal_label": "Dissolved arsenic (As)",
    "metal_unit": "ug/L",
    "indicators": {"pH": "pH units", "EC": "uS/cm", "Temp": "deg C"},   # first = primary indicator
    "group_col": "Season",            # comparison groups (all seasons with enough rows)
    "group_values": None,
    "animation_group_col": "Site",    # frames of animation 2
    "time_col": "Date/Time",

    # ---- unique filter (applied BEFORE cleaning) ----
    "filters": [
        {"column": "Sect", "op": "==", "value": "D/S"},
    ],
    "filter_description": "Downstream (D/S) section samples only (pH, EC and Temp were measured only at downstream/time-series sites)",

    # ---- cleaning / statistics rules ----
    "valid_ranges": {"pH": (0, 14)},
    "nonnegative": ["As", "EC"],
    "ddof": 1,
    "outlier_k": 1.5,
    "min_rows": 10,
    "min_group_rows": 3,
}
