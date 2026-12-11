# Roblox Soccer Ball Uploader

Workflow ini mengekstrak `Artefak.zip` dari root repository, memvalidasi isinya, lalu mengunggah 50 model FBX ke Roblox group. ZIP menjadi sumber utama untuk FBX, screenshot, dan manifest.

## Struktur repository

Unggah arsip bernama persis `Artefak.zip` ke root repository:

```
Ball-asset-generator/
├── .github/
│   └── workflows/
│       └── upload.yml
├── Artefak.zip
├── uploader.py
└── README.md
```

Isi arsip harus memiliki struktur:

```
Artefak.zip
├── fbx/
│   ├── SoccerBall_001.fbx
│   └── ... sampai SoccerBall_050.fbx
├── screenshot/
│   ├── SoccerBall_001.png
│   └── ... sampai SoccerBall_050.png
└── manifest.json
```

Workflow mengekstrak arsip ke root workspace. Folder `fbx/`, `screenshot/`, dan `manifest.json` hasil ekstraksi akan menggantikan hasil ekstraksi lama pada runner. Tidak perlu mengekstrak ZIP secara manual atau mengunggah FBX satu per satu.

## Persiapan Roblox API Key

Buat API key Open Cloud Roblox dengan izin **Asset: Write** dan akses yang sesuai untuk membuat aset milik group. Tambahkan key tersebut di repository:

**Settings → Secrets and variables → Actions → New repository secret**

Nama secret harus:

`ROBLOX_API_KEY`

Uploader akan membuat asset tipe **Model** untuk group ID `293996896`.

## Menjalankan upload

1. Pastikan `Artefak.zip` sudah berada di root repository.
2. Buka tab **Actions**.
3. Pilih **Upload 50 Soccer Balls to Roblox**.
4. Klik **Run workflow**.
5. Isi konfirmasi dengan `UPLOAD`.

Workflow memeriksa struktur ZIP, jumlah 50 FBX, 50 screenshot PNG, dan 50 item manifest sebelum memulai upload. Model diunggah satu per satu. Hasil yang berhasil langsung disimpan sehingga jika proses berhenti, CSV tetap berisi hasil parsial dari run tersebut.

## Hasil

Setelah workflow selesai, unduh artifact **Roblox-Asset-IDs**. Isinya:

- `asset_ids.csv`
- `asset_ids.json`

Kolom CSV mencakup nomor, nama, rarity, asset ID, URL Creator Store, dan nama FBX.

## Batasan

- Setiap FBX harus memenuhi batas ukuran yang diperiksa oleh `uploader.py`.
- Upload membuat Model asset di Roblox dengan kepemilikan group. Ini tidak otomatis memasukkan model ke dalam place Roblox Studio; asset ID hasil upload dapat digunakan untuk memasukkannya ke game.
- Menjalankan ulang workflow akan membuat upload baru dan dapat menghasilkan asset duplikat.
