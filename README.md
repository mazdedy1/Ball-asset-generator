# Roblox Soccer Ball Uploader

Workflow ini hanya mengunggah 50 model FBX yang sudah tersedia. Tidak ada proses generate model, Blender, atau screenshot.

## Struktur file yang harus diunggah

Simpan semua file FBX di folder `fbx/`. Letakkan `manifest.json` di root repository.

```
Ball-asset-generator/
├── .github/
│   └── workflows/
│       └── upload.yml
├── fbx/
│   ├── SoccerBall_001.fbx
│   ├── SoccerBall_002.fbx
│   └── ... sampai SoccerBall_050.fbx
├── manifest.json
├── uploader.py
└── README.md
```

Nama file di `manifest.json` harus sama persis dengan nama FBX. Manifest menjadi sumber nama dan rarity setiap model. Format item:

```json
{
  "number": 1,
  "name": "Classic Football",
  "rarity_stage": 1,
  "rarity_name": "Basic",
  "fbx": "SoccerBall_001.fbx"
}
```

Manifest lengkap berisi 50 item.

## Persiapan Roblox API Key

Buat API key Open Cloud Roblox dengan izin **Asset: Write** dan akses yang sesuai untuk membuat aset milik group. Tambahkan key tersebut di repository:

**Settings → Secrets and variables → Actions → New repository secret**

Nama secret harus:

`ROBLOX_API_KEY`

Uploader akan membuat asset tipe **Model** untuk group ID `293996896`.

## Menjalankan upload

1. Pastikan 50 FBX dan `manifest.json` sudah masuk ke repository.
2. Buka tab **Actions**.
3. Pilih **Upload 50 Soccer Balls to Roblox**.
4. Klik **Run workflow**.
5. Isi konfirmasi dengan `UPLOAD`.

Workflow memeriksa semua file sebelum memulai upload. Model diunggah satu per satu. Hasil yang berhasil langsung disimpan sehingga jika proses berhenti, CSV tetap berisi hasil parsial dari run tersebut.

## Hasil

Setelah workflow selesai, unduh artifact **Roblox-Asset-IDs**. Isinya:

- `asset_ids.csv`
- `asset_ids.json`

Kolom CSV mencakup nomor, nama, rarity, asset ID, URL Creator Store, dan nama FBX.

## Batasan

- Assets API Roblox saat ini membatasi ukuran upload model hingga 20 MiB per file. File yang lebih besar akan ditolak sebelum proses upload.
- Upload membuat Model asset di Roblox dengan kepemilikan group. Ini tidak otomatis memasukkan model ke dalam place Roblox Studio; asset ID hasil upload dapat digunakan untuk memasukkannya ke game.
- Menjalankan ulang workflow akan membuat upload baru dan dapat menghasilkan asset duplikat.
