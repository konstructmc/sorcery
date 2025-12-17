import json
import os
import shutil
import zipfile
from pathlib import Path

DATA_PATH = "data.json"


def load_data():
    try:
        with open(DATA_PATH, "r") as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("Error: Data file is corrupted.")
        return {}


DATA = load_data()


def create_pack():
    id = DATA.get("id", "test")
    pack_dir = Path(id)
    if pack_dir.exists():
        print(f"Error: Directory '{id}' already exists.")
        return

    os.mkdir(pack_dir)
    os.mkdir(pack_dir / "assets")
    os.mkdir(pack_dir / "assets" / id)
    os.mkdir(pack_dir / "assets" / id / "textures")
    os.mkdir(pack_dir / "assets" / id / "textures" / "item")
    os.mkdir(pack_dir / "assets" / id / "models")
    os.mkdir(pack_dir / "assets" / id / "models" / "item")
    os.mkdir(pack_dir / "assets" / "minecraft")
    os.mkdir(pack_dir / "assets" / "minecraft" / "items")

    with open(pack_dir / "pack.mcmeta", "w") as pack_file:
        pack_file.write(
            json.dumps(
                {
                    "pack": {
                        "pack_format": 64,
                        "description": DATA.get(
                            "description", "A custom resource pack"
                        ),
                    }
                },
                indent=4,
            )
        )

    for item in DATA.get("items", []):
        item_id = item.get("id")
        parent = item.get("parent")
        texture_path = item.get("texture_path")

        if not item_id or not parent or not texture_path:
            continue

        model_data = {
            "parent": "item/generated",
            "textures": {"layer0": f"{id}:item/{item_id}"},
        }

        item_data = {
            "model": {
                "type": "select",
                "property": "custom_model_data",
                "fallback": {"type": "model", "model": f"minecraft:item/{parent}"},
                "cases": [
                    {
                        "when": item_id,
                        "model": {"type": "model", "model": f"{id}:item/{item_id}"},
                    }
                ],
            }
        }

        with open(
            pack_dir / "assets" / id / "models" / "item" / f"{item_id}.json", "w"
        ) as model_file:
            model_file.write(json.dumps(model_data, indent=4))

        with open(
            pack_dir / "assets" / "minecraft" / "items" / f"{parent}.json", "w"
        ) as item_file:
            item_file.write(json.dumps(item_data, indent=4))

        shutil.copyfile(
            texture_path,
            pack_dir / "assets" / id / "textures" / "item" / f"{item_id}.png",
        )

    zip_filename = f"{id}_resource_pack.zip"
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(pack_dir):
            for file in files:
                file_path = Path(root) / file
                zipf.write(file_path, file_path.relative_to(pack_dir.parent))
                
    print(f"Resource pack '{zip_filename}' created successfully.")


if __name__ == "__main__":
    create_pack()
