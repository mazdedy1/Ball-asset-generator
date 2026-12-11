import os, json, time, pathlib, sys, csv
import requests

API_KEY=os.environ["ROBLOX_API_KEY"]
GROUP_ID="293996896"
ROOT=pathlib.Path(os.environ.get("OUTPUT_DIR","output"))
BASE="https://apis.roblox.com/assets/v1"
HEADERS={"x-api-key":API_KEY}
manifest=json.loads((ROOT/"manifest.json").read_text())
results=[]
for i,item in enumerate(manifest["balls"],1):
    path=ROOT/"fbx"/item["fbx"]
    if not path.is_file():
        raise SystemExit(f"Missing FBX: {path}")
    metadata={
        "assetType":"Model",
        "displayName":item["name"],
        "description":"Procedurally generated soccer ball model.",
        "creationContext":{"creator":{"groupId":int(GROUP_ID)}}
    }
    print(f"[{i}/50] Uploading {item['name']} ({path.stat().st_size} bytes)",flush=True)
    with path.open("rb") as fh:
        response=requests.post(
            f"{BASE}/assets",
            headers=HEADERS,
            data={"request":json.dumps(metadata)},
            files={"fileContent":(path.name,fh,"model/fbx")},
            timeout=180
        )
    if response.status_code not in (200,201):
        print(response.text[:2000],file=sys.stderr)
        response.raise_for_status()
    payload=response.json()
    op_path=payload.get("path","")
    if not op_path:
        raise RuntimeError(f"No operation path in response: {payload}")
    op_url=op_path if op_path.startswith("http") else f"{BASE}/{op_path}"
    asset_id=None
    for attempt in range(60):
        op=requests.get(op_url,headers=HEADERS,timeout=30)
        op.raise_for_status()
        state=op.json()
        if state.get("done"):
            if state.get("error"):
                raise RuntimeError(f"Roblox rejected {item['name']}: {state['error']}")
            asset_id=(state.get("response") or {}).get("assetId")
            if not asset_id:
                raise RuntimeError(f"Operation completed without assetId: {state}")
            break
        time.sleep(5)
    if not asset_id:
        raise TimeoutError(f"Timed out waiting for {item['name']}")
    result={"number":item["number"],"name":item["name"],"asset_id":str(asset_id),"url":f"https://create.roblox.com/store/asset/{asset_id}","fbx":item["fbx"]}
    results.append(result)
    with (ROOT/"asset_ids.csv").open("w", newline="", encoding="utf-8") as csvfile:
        writer=csv.DictWriter(csvfile, fieldnames=["number","name","asset_id","url","fbx"])
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    print(f"Created asset {asset_id}",flush=True)
print(f"Uploaded {len(results)} models to group {GROUP_ID}")
