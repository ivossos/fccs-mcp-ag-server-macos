"""Check unbalanced entities for 2024 - from bottom level to top level.

An entity is considered unbalanced if:
Total Assets ≠ Total Liabilities and Equity
"""

import asyncio
import csv
import sys
from pathlib import Path
from typing import Optional, Dict, List, Tuple

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fccs_agent.config import load_config
from fccs_agent.agent import initialize_agent, close_agent
from fccs_agent.tools.data import smart_retrieve


# Tolerance for balance check (entities within this amount are considered balanced)
BALANCE_TOLERANCE = 0.01


def load_entity_hierarchy_from_csv(csv_path: Path) -> List[Dict]:
    """Load entity hierarchy from CSV metadata file.
    
    Returns list of entities with their hierarchy information.
    """
    entities_map = {}  # entity_name -> entity_info
    children_map = {}  # parent_name -> list of child names
    
    # Read CSV file
    encodings = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
    rows = []
    
    for encoding in encodings:
        try:
            with open(csv_path, "r", encoding=encoding) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                if rows:
                    break
        except Exception as e:
            if encoding == encodings[-1]:
                raise
            continue
    
    if not rows:
        return []
    
    # Build parent-child relationships
    processed = 0
    for row in rows:
        # Handle column names with leading spaces - try both variations
        entity_name = (row.get("Entity") or "").strip()
        parent_name = (row.get(" Parent") or row.get("Parent") or "").strip()
        
        if not entity_name or entity_name == "Entity":  # Skip header or empty
            continue
        
        processed += 1
        # Initialize entity info
        entities_map[entity_name] = {
            "name": entity_name,
            "parent": parent_name if parent_name and parent_name != "Entity" else None,
            "children": []
        }
        
        # Track children
        if parent_name and parent_name != "Entity":
            if parent_name not in children_map:
                children_map[parent_name] = []
            children_map[parent_name].append(entity_name)
    
    # Link children to parents
    for entity_name, entity_info in entities_map.items():
        if entity_name in children_map:
            entity_info["children"] = children_map[entity_name]
    
    if not entities_map:
        return []
    
    # Calculate levels (bottom level = 0 for leaf nodes, increasing upward)
    def calculate_level(entity_name: str, visited: set = None) -> int:
        """Calculate level of entity (0 = bottom/leaf, increasing upward)."""
        if visited is None:
            visited = set()
        
        if entity_name in visited:
            # Circular reference, return 0
            return 0
        
        visited.add(entity_name)
        
        entity_info = entities_map.get(entity_name)
        if not entity_info:
            return 0
        
        children = entity_info.get("children", [])
        
        # If no children, this is a leaf node (bottom level = 0)
        if not children:
            return 0
        
        # Level is max of children's levels + 1
        # Use a new visited set for each child to allow proper traversal
        child_levels = []
        for child in children:
            child_level = calculate_level(child, set(visited))  # Create new set for each child
            child_levels.append(child_level)
        
        return max(child_levels) + 1 if child_levels else 0
    
    # Calculate levels for all entities
    entities_list = []
    try:
        for entity_name, entity_info in entities_map.items():
            try:
                level = calculate_level(entity_name)
                is_leaf = len(entity_info.get("children", [])) == 0
                
                entities_list.append({
                    "name": entity_name,
                    "level": level,
                    "parent": entity_info["parent"],
                    "is_leaf": is_leaf,
                    "children_count": len(entity_info.get("children", []))
                })
            except Exception as e:
                # Skip entities that cause errors in level calculation
                print(f"Warning: Error calculating level for {entity_name}: {e}", file=sys.stderr)
                continue
    except Exception as e:
        print(f"Error in level calculation: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
    
    return entities_list


async def get_balance_sheet_values(entity_name: str, year: str = "FY24") -> Optional[Tuple[float, float, float]]:
    """Get balance sheet values for an entity.
    
    Returns: (Total Assets, Total Liabilities and Equity, Difference) or None if error.
    """
    try:
        # Get Total Assets
        assets_result = await smart_retrieve(
            account="FCCS_Total Assets",
            entity=entity_name,
            period="Dec",
            years=year,
            scenario="Actual"
        )
        
        # Get Total Liabilities and Equity
        liabilities_result = await smart_retrieve(
            account="FCCS_Total Liabilities and Equity",
            entity=entity_name,
            period="Dec",
            years=year,
            scenario="Actual"
        )
        
        assets_value = None
        liabilities_value = None
        
        if assets_result.get("status") == "success":
            data = assets_result.get("data", {})
            rows = data.get("rows", [])
            if rows and rows[0].get("data"):
                value = rows[0]["data"][0]
                if value is not None:
                    assets_value = float(value)
        
        if liabilities_result.get("status") == "success":
            data = liabilities_result.get("data", {})
            rows = data.get("rows", [])
            if rows and rows[0].get("data"):
                value = rows[0]["data"][0]
                if value is not None:
                    liabilities_value = float(value)
        
        # If both values are None, entity might not have data
        if assets_value is None and liabilities_value is None:
            return None
        
        # If one is None, treat as 0 for calculation
        assets_value = assets_value if assets_value is not None else 0.0
        liabilities_value = liabilities_value if liabilities_value is not None else 0.0
        
        difference = assets_value - liabilities_value
        
        return (assets_value, liabilities_value, difference)
        
    except Exception as e:
        # Silently handle errors - entity might not exist or have data
        return None


async def check_unbalanced_entities_2024():
    """Check unbalanced entities for 2024, from bottom to top level."""
    print("=" * 80)
    print("UNBALANCED ENTITIES CHECK - 2024")
    print("Checking from bottom level to top level")
    print("=" * 80)
    print()
    
    try:
        config = load_config()
        await initialize_agent(config)
        print("[OK] Connected to FCCS")
        print()
        
        # Load entity hierarchy from CSV metadata file
        project_root = Path(__file__).parent.parent
        entity_csv_path = project_root / "Ravi_ExportedMetadata_Entity.csv"
        
        if not entity_csv_path.exists():
            print(f"[ERROR] Entity metadata file not found: {entity_csv_path}")
            await close_agent()
            return
        
        print(f"Loading entity hierarchy from: {entity_csv_path.name}")
        all_entities = load_entity_hierarchy_from_csv(entity_csv_path)
        if not all_entities:
            print("[ERROR] No entities loaded from CSV file")
            print("Please check that the CSV file exists and has the correct format")
            await close_agent()
            return
        print(f"[OK] Loaded {len(all_entities)} entities from CSV")
        print()
        
        # Filter out system entities
        exclude_keywords = ["FCCS_Global Assumptions", "FCCS_Entity Total", "Entity"]
        filtered_entities = [
            e for e in all_entities 
            if not any(kw in e["name"] for kw in exclude_keywords)
        ]
        
        # Sort by level (bottom level first, then going up)
        # Within same level, sort by name for consistency
        filtered_entities.sort(key=lambda x: (x["level"], x["name"]))
        
        if filtered_entities:
            print(f"[OK] Found {len(filtered_entities)} entities to check")
            print(f"Levels range from {min(e['level'] for e in filtered_entities)} (bottom) to {max(e['level'] for e in filtered_entities)} (top)")
        else:
            print("[WARNING] No entities found after filtering")
            await close_agent()
            return
        print()
        
        # Check balance for each entity
        print("Checking balance for each entity (Assets vs Liabilities + Equity)...")
        print("(This may take several minutes)")
        print()
        
        unbalanced_entities = []
        checked = 0
        no_data = 0
        
        for entity_info in filtered_entities:
            checked += 1
            entity_name = entity_info["name"]
            
            if checked % 20 == 0:
                print(f"  Progress: {checked}/{len(filtered_entities)} (Found {len(unbalanced_entities)} unbalanced, {no_data} no data)...")
            
            balance_values = await get_balance_sheet_values(entity_name, "FY24")
            
            if balance_values is None:
                no_data += 1
                continue
            
            assets, liabilities, difference = balance_values
            
            # Check if unbalanced (difference outside tolerance)
            if abs(difference) > BALANCE_TOLERANCE:
                unbalanced_entities.append({
                    "name": entity_name,
                    "level": entity_info["level"],
                    "parent": entity_info["parent"],
                    "is_leaf": entity_info["is_leaf"],
                    "assets": assets,
                    "liabilities_equity": liabilities,
                    "difference": difference
                })
        
        print()
        print("=" * 80)
        print("RESULTS - UNBALANCED ENTITIES FOR 2024")
        print("=" * 80)
        print()
        
        if not unbalanced_entities:
            print("✓ No unbalanced entities found!")
            print(f"All {checked - no_data} entities with data are balanced.")
        else:
            # Sort by level (bottom to top), then by absolute difference (largest first)
            unbalanced_entities.sort(key=lambda x: (x["level"], -abs(x["difference"])))
            
            print(f"Found {len(unbalanced_entities)} unbalanced entities:")
            print()
            print(f"{'Level':<6} {'Entity':<50} {'Assets':>20} {'Liab+Equity':>20} {'Difference':>20}")
            print("-" * 120)
            
            # Group by level for better readability
            current_level = None
            for entity in unbalanced_entities:
                if current_level != entity["level"]:
                    if current_level is not None:
                        print()
                    level_label = "BOTTOM" if entity["level"] == 0 else f"LEVEL {entity['level']}"
                    print(f"\n{level_label} (Level {entity['level']}):")
                    print("-" * 120)
                    current_level = entity["level"]
                
                entity_name = entity["name"][:48]  # Truncate if too long
                leaf_indicator = " [LEAF]" if entity["is_leaf"] else ""
                print(f"{entity['level']:<6} {entity_name:<50}{leaf_indicator} ${entity['assets']:>19,.2f} ${entity['liabilities_equity']:>19,.2f} ${entity['difference']:>19,.2f}")
            
            print()
            print("=" * 120)
            print("SUMMARY")
            print("=" * 120)
            print(f"Total entities checked: {checked}")
            print(f"Entities with data: {checked - no_data}")
            print(f"Unbalanced entities: {len(unbalanced_entities)}")
            print(f"Balanced entities: {checked - no_data - len(unbalanced_entities)}")
            print()
            
            # Statistics by level
            print("Unbalanced entities by level:")
            level_counts = {}
            for entity in unbalanced_entities:
                level = entity["level"]
                level_counts[level] = level_counts.get(level, 0) + 1
            
            for level in sorted(level_counts.keys()):
                count = level_counts[level]
                level_label = "BOTTOM" if level == 0 else f"LEVEL {level}"
                print(f"  {level_label}: {count} entities")
            
            print()
            # Largest imbalances
            largest_imbalances = sorted(unbalanced_entities, key=lambda x: abs(x["difference"]), reverse=True)[:10]
            print("Top 10 largest imbalances:")
            for i, entity in enumerate(largest_imbalances, 1):
                print(f"  {i}. {entity['name']}: ${abs(entity['difference']):,.2f}")
        
        await close_agent()
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(check_unbalanced_entities_2024())

