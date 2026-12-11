import csv
import json
import os
import pathlib
import sys
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parent
FBX_DIR = ROOT / "fbx"
MANIFEST_PATH = ROOT / "manifest.json"
OUTPUT_DIR = ROOT / "results"
CSV_PATH = OUTPUT_DIR / "asset_ids.csv"
JSON_PATH = OUTPUT_DIR / "asset_ids.json"

API_KEY = os.environ.get("ROBLOX_API_KEY", "").strip()
GROUP_ID = 293996896
API_BASE = "https://apis.roblox.com/assets/v1"
MAX_FILE_SIZE = 20 * 1024 * 1024
POLL_INTERVAL = 5
MAX_POLLS = 120
SESSION = requests.Session()


def fail(message):
    print(f"::error::{message}", file=sys.stderr)
    raise SystemExit(message)


def load_manifest():
    if not MANIFEST_PATH.is_file():
        fail("manifest.json tidak ditemukan di root repository.")
    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"manifest.json tidak valid: {exc}")

    balls = data.get("balls")
    if not isinstance(balls, list) or not balls:
        fail("manifest.json harus memiliki array 'balls'.")
    if data.get("total", len(balls)) != len(balls):
        fail("Nilai 'total' tidak sama dengan jumlah data di 'balls'.")

    seen_numbers = set()
    seen_files = set()
    for item in balls:
        for key in ("number", "name", "fbx"):
            if key not in item:
                fail(f"Data bola kehilangan field wajib: {key}")
        number = int(item["number"])
        filename = pathlib.Path(str(item["fbx"])).name
        if filename != item["fbx"] or not filename.lower().endswith(".fbx"):
            fail(f"Nama FBX tidak valid: {item['fbx']}")
        if number in seen_numbers or filename in seen_files:
            fail(f"Nomor atau nama FBX duplikat: {number}, {filename}")
        seen_numbers.add(number)
        seen_files.add(filename)

    return sorted(balls, key=lambda x: int(x["number"]))


def save_results(results):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fields = ["number", "name", "rarity_name", "rarity_stage", "asset_id", "asset_url", "fbx"]
    with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    JSON_PATH.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")


def upload_one(item, index, total):
    filename = item["fbx"]
    path = FBX_DIR / filename
    if not path.is_file():
        fail(f"FBX tidak ditemukan: fbx/{filename}")

    size = path.stat().st_size
    if size == 0:
        fail(f"File FBX kosong: {filename}")
    if size > MAX_FILE_SIZE:
        fail(f"{filename} berukuran {size} bytes; batas Assets API saat ini 20 MiB per file.")

    metadata = {
        "assetType": "Model",
        "displayName": str(item["name"])[:50],
        "description": (
            f"Soccer ball model. Rarity: {item.get('rarity_name', 'Unspecified')}. "
            "Uploaded automatically through Roblox Open Cloud."
        )[:1000],
        "creationContext": {"creator": {"groupId": str(GROUP_ID)}},
    }

    print(f"[{index}/{total}] Upload: {item['name']} ({filename}, {size} bytes)", flush=True)
    headers = {"x-api-key": API_KEY}
    with path.open("rb") as file_handle:
        response = SESSION.post(
            f"{API_BASE}/assets",
            headers=headers,
            data={"request": json.dumps(metadata, separators=(",", ":"))},
            files={"fileContent": (filename, file_handle, "model/fbx")},
            timeout=(30, 300),
        )

    if response.status_code != 200:
        fail(f"Roblox upload gagal untuk {filename}: HTTP {response.status_code} - {response.text[:1500]}")

    payload = response.json()
    operation_path = payload.get("path")
    if not operation_path:
        fail(f"Respons Roblox tidak berisi operation path: {payload}")

    operation_url = (
        operation_path if operation_path.startswith("https://")
        else f"{API_BASE}/{operation_path.lstrip('/')}"
    )

    for _ in range(MAX_POLLS):
        status = SESSION.get(operation_url, headers=headers, timeout=30)
        status.raise_for_status()
        operation = status.json()

        if operation.get("done"):
            if operation.get("error") or operation.get("status") == "FAILED":
                fail(f"Roblox menolak {filename}: {operation}")
            asset = operation.get("response") or {}
            asset_id = asset.get("assetId")
            if not asset_id and isinstance(asset.get("path"), str):
                asset_id = asset["path"].rstrip("/").split("/")[-1]
            if not asset_id:
                fail(f"Upload selesai tetapi assetId tidak ditemukan: {operation}")
            return {
                "number": int(item["number"]),
                "name": item["name"],
                "rarity_name": item.get("rarity_name", ""),
                "rarity_stage": item.get("rarity_stage", ""),
                "asset_id": str(asset_id),
                "asset_url": f"https://create.roblox.com/store/asset/{asset_id}",
                "fbx": filename,
            }

        time.sleep(POLL_INTERVAL)

    fail(f"Waktu tunggu habis untuk {filename}.")


def main():
    if not API_KEY:
        fail("GitHub Secret ROBLOX_API_KEY belum diatur.")

    balls = load_manifest()
    if len(balls) != 50:
        fail(f"Manifest harus berisi 50 bola; ditemukan {len(balls)}.")

    missing = [item["fbx"] for item in balls if not (FBX_DIR / item["fbx"]).is_file()]
    if missing:
        fail("FBX belum lengkap. File hilang: " + ", ".join(missing[:20]))

    too_large = [
        f"{item['fbx']} ({(FBX_DIR / item['fbx']).stat().st_size} bytes)"
        for item in balls
        if (FBX_DIR / item["fbx"]).stat().st_size > MAX_FILE_SIZE
    ]
    if too_large:
        fail("Ada FBX melebihi batas 20 MiB: " + "; ".join(too_large))

    print(f"Validasi selesai: {len(balls)} FBX. Target group ID: {GROUP_ID}", flush=True)
    results = []
    save_results(results)

    for index, item in enumerate(balls, start=1):
        result = upload_one(item, index, len(balls))
        results.append(result)
        save_results(results)
        print(f"Berhasil: asset ID {result['asset_id']}", flush=True)

    print(f"Selesai. {len(results)} model berhasil diunggah ke group {GROUP_ID}.", flush=True)


if __name__ == "__main__":
    main()
