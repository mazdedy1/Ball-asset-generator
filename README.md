# Football Animation Package

Animasi untuk game (rig **R15**):

| Set | File | Durasi | Loop | Priority | Catatan |
|---|---|---|---|---|---|
| User | `Player_Throw` | 1.2333 s | tidak | Action | **R15 hasil porting dari Throw R6 asli**; marker `Smash` 0.133, `Smash` 0.6, `Throw` 0.983 |
| User | `Player_PullUp` | 0.6667 s | ya | Action | klip R15 asli dari game, diekspor apa adanya |
| Footballer | `Footballer_Idle` | 2.0 s | ya | Idle | dibuat baru |
| Footballer | `Footballer_Walk` | 1.0 s | ya | Movement | dibuat baru |
| Footballer | `Footballer_Attack` | 1.2 s | tidak | Action | tendangan, dibuat baru |

Kenapa animasi user sebelumnya bukan R15: lihat `docs/DIAGNOSIS.md` (Throw memakai rig dan klip R6; ID yang terdaftar adalah placeholder kosong).

## Isi
```
animations/r15/   semua animasi R15 (root HumanoidRootPart). Player_* hanya ada di sini.
animations/fbx/   Footballer_* untuk rig Bone/FBX (root Root > HumanoidRootNode); jangan dipakai kecuali inspector menunjukkan itu
data/             original_player_animations.json (data Throw R6 + PullUp dari World.rbxl)
scripts/          validate_animations.py, upload_animations.py, port_player_animations.py, generate_football_animations.py
tools/            rbxl_reader.py, extract_original_player_animations.py
game-patches/     patch ThrowController untuk rig R15 (+ README urutan)
studio/           RigInspector (read-only), AnimationConfig, ApplyAnimAttributes (dry-run default)
.github/workflows/upload-animations.yml
```

## Mendapat ID
**Jalur A - GitHub Actions.** Push repo; buat secret `ROBLOX_API_KEY` (Assets read+write) dan `ROBLOX_GROUP_ID`;
*Actions -> Upload Football Animations -> Run workflow* (`set` = all/player/football, `dry_run` untuk uji).
ID muncul di Job summary dan artifact sebagai blok siap tempel (`output/game_config_snippets.lua`):
`Player = { Throw = {Id, Length}, PullUp = {...} }` untuk `AnimationIds.lua` dan `Animations = {...}` untuk `FootballAssets.lua`.
> Belum terbukti: Open Cloud mungkin menolak aset tipe `Animation`. Jika HTTP 400/415, pakai Jalur B.

**Jalur B - manual lewat Studio.** Seret file `.rbxmx` dari `animations/r15/` ke Workspace -> klik kanan tiap `KeyframeSequence`
-> **Save to Roblox** (pilih grup pemilik game) -> salin ID. Isi `Length` sesuai tabel di atas.

## Memasang di game
1. Isi `Player` di `AnimationIds.lua` dan `Animations` di `FootballAssets.lua` dengan ID baru (ganti ID placeholder lama).
2. Terapkan `game-patches/ThrowController.r15.patch` (setelah langkah 1; lihat `game-patches/README.md`).
3. PullUp: `GetPullUpLength()` memakai `Length` yang Anda isi; kecepatan = Length / `Training.RepInterval`, jadi isi **0.6667**.

## Verifikasi yang sudah dijalankan
- `python scripts/validate_animations.py`: XML, pose, durasi, loop, priority, marker, rotasi ortonormal.
- Porting Throw: posisi genggaman tangan kanan R6 asli (rumus Motor6D) vs hasil R15 (sendi `PullUpRig` asli) sepanjang 1.2333 s
  berselisih ~0.2-0.6 stud (lengan R15 lebih panjang); kemiringan badan identik.
- Footballer: foot-planting kaki tumpu < 0.01 stud, loop menutup tepat, siku hanya menekuk ke depan.
- Uploader diuji terhadap server Open Cloud tiruan (5 file, ID tertulis dengan format game).
Belum diuji di Roblox Studio/Open Cloud sungguhan.

## Batasan
- Footballer: tanpa IK; panjang kaki rata-rata (selisih sampai ~0.07 stud). Model berupa `StaticRig` (weld, tanpa Motor6D/Bone) tidak akan bergerak.
- Throw R15: lengan R15 lebih panjang dari R6, tangan menjangkau ~0.5 stud lebih jauh; tinggi rig dan offset genggaman makanan perlu dicek visual.
