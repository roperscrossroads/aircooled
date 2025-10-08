#!/usr/bin/env python3
"""
Rename summary files to use top topics instead of long titles
"""
import re
from pathlib import Path

# Mapping of old filename to new filename based on key topics
renames = {
    "01-PART_24": "part-24-exhaust-muffler-gaskets",
    "02-PART_23": "part-23-oil-lines-thermostat-pump",
    "03-PART_22": "part-22-moustache-bar-clearance",
    "04-PART_21": "part-21-ht-leads-timing",
    "05-PART_20": "part-20-fuel-oil-breather-lines",
    "06-PART_19": "part-19-alternator-fan-shroud",
    "07-PART_18": "part-18-sidewinder-exhaust-studs",
    "08-PART_17": "part-17-throttle-linkage",
    "09-PART_16": "part-16-engine-tins",
    "10-PART_15": "part-15-long-block-ancillaries",
    "11-PART_14": "part-14-flywheel-main-seal",
    "12-PART_13": "part-13-sump-release-valves",
    "13-PART_12": "part-12-long-block-assembly",
    "14-PART_11": "part-11-rocker-geometry-pushrods",
    "15-PART_10": "part-10-compression-ratio",
    "16-PART_9": "part-09-short-block-crankshaft",
    "17-PART_8": "part-08-painting-as41-case",
    "18-PART_7": "part-07-cb-race-rods-balancing",
    "19-PART_6": "part-06-dialing-cam-timing",
    "20-PART_5": "part-05-crankshaft-end-float",
    "21-PART_4": "part-04-camshaft-tolerances",
    "22-PART_3": "part-03-crank-gear-installation",
    "23-PART_2": "part-02-case-inspection",
    "24-PART_1": "part-01-unboxing-shipment",
}

def main():
    summaries_dir = Path("summaries-withlinks")

    if not summaries_dir.exists():
        print("Error: summaries-withlinks directory not found")
        return

    # First, create a mapping of old to new filenames
    file_mapping = {}

    for old_file in summaries_dir.glob("*.md"):
        if old_file.name == "INDEX.md":
            continue

        # Find the matching rename pattern
        for old_prefix, new_name in renames.items():
            if old_file.name.startswith(old_prefix):
                new_filename = f"{new_name}.md"
                file_mapping[old_file.name] = new_filename
                print(f"Will rename: {old_file.name} -> {new_filename}")
                break

    # Rename files
    for old_name, new_name in file_mapping.items():
        old_path = summaries_dir / old_name
        new_path = summaries_dir / new_name
        old_path.rename(new_path)
        print(f"✓ Renamed: {new_name}")

    # Update INDEX.md
    index_path = summaries_dir / "INDEX.md"
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace all old filenames with new ones
    for old_name, new_name in file_mapping.items():
        content = content.replace(old_name, new_name)

    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"\n✓ Updated INDEX.md with new filenames")
    print(f"✓ Renamed {len(file_mapping)} files")

if __name__ == "__main__":
    main()
