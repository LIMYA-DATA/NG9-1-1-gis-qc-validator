import arcpy
import csv
from collections import Counter

# 1. SET YOUR PATHS (Keep the r"" prefix to avoid Windows backslash errors)
road_layer = r"C:\GIS_Portfolio\NG911_QC\CumberlandCounty_Road_Centerlines202601.shp"
output_csv = r"C:\GIS_Portfolio\NG911_QC\NG911_QC_Report.csv"

# 2. EXACT NENA STA-006 FIELD NAMES FROM YOUR TABLE
id_field = "RCL_NGUID"
street_name_field = "St_Name"
from_left = "FromAddr_L"
to_left = "ToAddr_L"
from_right = "FromAddr_R"
to_right = "ToAddr_R"

errors = []
seen_ids = []

# 3. RUN CHECKS USING ARCPY SEARCH CURSOR
fields = [id_field, street_name_field, from_left, to_left, from_right, to_right]

with arcpy.da.SearchCursor(road_layer, fields) as cursor:
    for row in cursor:
        rec_id, st_name, l_from, l_to, r_from, r_to = row

        # Check A: Missing / Blank Street Name
        if st_name is None or str(st_name).strip() == "":
            errors.append([rec_id, "NULL_STREET_NAME", "St_Name is blank or null"])

        # Check B: Reversed Left Address Range (From > To)
        if l_from is not None and l_to is not None:
            try:
                if int(l_from) > int(l_to):
                    errors.append([rec_id, "INVALID_LEFT_RANGE", f"FromAddr_L ({l_from}) > ToAddr_L ({l_to})"])
            except ValueError:
                errors.append([rec_id, "NON_NUMERIC_LEFT_RANGE", f"Invalid text: {l_from} - {l_to}"])

        # Check C: Reversed Right Address Range (From > To)
        if r_from is not None and r_to is not None:
            try:
                if int(r_from) > int(r_to):
                    errors.append([rec_id, "INVALID_RIGHT_RANGE", f"FromAddr_R ({r_from}) > ToAddr_R ({r_to})"])
            except ValueError:
                errors.append([rec_id, "NON_NUMERIC_RIGHT_RANGE", f"Invalid text: {r_from} - {r_to}"])

        # Collect IDs for duplicate check
        seen_ids.append(rec_id)

# Check D: Duplicate RCL_NGUID values
id_counts = Counter(seen_ids)
for rec_id, count in id_counts.items():
    if count > 1:
        errors.append([rec_id, "DUPLICATE_NGUID", f"RCL_NGUID appears {count} times"])

# 4. EXPORT SUMMARY REPORT TO CSV
with open(output_csv, mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["RCL_NGUID", "Error_Type", "Description"])
    writer.writerows(errors)

print(f"QC Complete! Found {len(errors)} total issues. Report saved to: {output_csv}")
