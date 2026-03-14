#!/usr/bin/env python3
"""
Generate spatial_memory.json for yizhong_school from CSV files.
"""
import os
import json

def main():
    base_path = "generative_agents/environment/frontend_server/static_dirs/assets/yizhong_school/matrix/special_blocks"
    
    # Load sector_blocks.csv: id, world, sector
    sectors = {}
    with open(os.path.join(base_path, "sector_blocks.csv"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 3:
                continue
            sector_id, world, sector = parts[:3]
            sectors[sector] = world
    
    # Load arena_blocks.csv: id, world, sector, arena
    arenas = {}
    with open(os.path.join(base_path, "arena_blocks.csv"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 4:
                continue
            arena_id, world, sector, arena = parts[:4]
            if sector not in arenas:
                arenas[sector] = []
            arenas[sector].append(arena)
    
    # Load game_object_blocks.csv: id, world, sector, arena, object
    objects = {}
    with open(os.path.join(base_path, "game_object_blocks.csv"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 5:
                continue
            obj_id, world, sector, arena, obj = parts[:5]
            if not obj:  # empty object
                continue
            key = (sector, arena)
            if key not in objects:
                objects[key] = []
            objects[key].append(obj)
    
    # Build spatial memory tree
    spatial_memory = {}
    world_name = "一中"
    spatial_memory[world_name] = {}
    
    for sector, world in sectors.items():
        if world != world_name:
            continue
        spatial_memory[world_name][sector] = {}
        sector_arenas = arenas.get(sector, [])
        for arena in sector_arenas:
            spatial_memory[world_name][sector][arena] = objects.get((sector, arena), [])
    
    # Output JSON
    output_path = "generative_agents/environment/frontend_server/storage/base_yizhong_school/spatial_memory_template.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(spatial_memory, f, indent=2, ensure_ascii=False)
    print(f"Generated spatial memory template at {output_path}")
    
    # Also copy to each persona's bootstrap_memory folder
    personas_dir = "generative_agents/environment/frontend_server/storage/base_yizhong_school/personas"
    if os.path.exists(personas_dir):
        for persona_name in os.listdir(personas_dir):
            persona_path = os.path.join(personas_dir, persona_name)
            if os.path.isdir(persona_path):
                bootstrap_dir = os.path.join(persona_path, "bootstrap_memory")
                os.makedirs(bootstrap_dir, exist_ok=True)
                target_path = os.path.join(bootstrap_dir, "spatial_memory.json")
                with open(target_path, "w", encoding="utf-8") as f:
                    json.dump(spatial_memory, f, indent=2, ensure_ascii=False)
                print(f"Copied to {target_path}")
    else:
        print(f"Personas directory not found: {personas_dir}")

if __name__ == "__main__":
    main()