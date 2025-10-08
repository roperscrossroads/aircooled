#!/usr/bin/env python3
"""
Fix the title (first line) in all summary markdown files
"""
import re
from pathlib import Path

def extract_part_info(filename):
    """Extract part number and title from filename"""
    # Filename format: part-XX-topic-words.md
    match = re.match(r'part-(\d+)-(.+)\.md', filename)
    if match:
        part_num = int(match.group(1))
        topics = match.group(2).replace('-', ' ').title()
        return part_num, topics
    return None, None

def fix_title(file_path):
    """Fix the first line of a summary file"""
    part_num, topics = extract_part_info(file_path.name)

    if not part_num:
        print(f"  ⚠ Skipping {file_path.name}")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    if not lines:
        return

    # Create new clean title
    new_title = f"# Part {part_num}: {topics}\n"

    # Replace first line
    lines[0] = new_title

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)

    print(f"  ✓ {file_path.name}: Part {part_num}: {topics}")

def main():
    summaries_dir = Path("summaries-withlinks")

    if not summaries_dir.exists():
        print("Error: summaries-withlinks directory not found")
        return

    print("Fixing summary file titles...")
    print("-" * 60)

    count = 0
    for md_file in sorted(summaries_dir.glob("part-*.md")):
        fix_title(md_file)
        count += 1

    print("-" * 60)
    print(f"✓ Fixed {count} file titles")

if __name__ == "__main__":
    main()
