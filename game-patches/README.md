# Patch game: Throw memakai rig R15

Penyebab "animasi user tidak R15": `ThrowController` memakai `ReplicatedStorage.Rigs.ThrowRig`, rig **R6**
(`Torso`, `Right Arm`, `Right Hip`, ... , Humanoid `RigType = 0`), dan klip Throw aslinya juga R6
(`HumanoidRootPart > Torso > Right Arm ...`). Selain itu `AnimationIds.Player` masih berisi dua ID placeholder
(klip kosong dengan root `Root > HumanoidRootNode`) yang menimpa klip asli di `ReplicatedStorage.Animations`.

## Urutan
1. Upload `Player_Throw` + `Player_PullUp` (workflow dengan `set = player`, atau manual di Studio).
2. Tempel blok `Player = { ... }` dari `output/game_config_snippets.lua` ke `ReplicatedStorage/Config/AnimationIds.lua`
   (Throw `Length = 1.2333`, PullUp `Length = 0.6667`).
3. Terapkan patch (di root project Rojo):  `patch -p1 < game-patches/ThrowController.r15.patch`
   (atau salin `src/.../ThrowController.lua` yang sudah dipatch).

Jangan lakukan langkah 3 sebelum langkah 2: dengan Id kosong, `AnimationLibrary.GetThrowId()` kembali ke
`KeyframeSequence` Throw R6 di dunia, yang tidak cocok dengan rig R15.

## Isi patch (hanya `ThrowController.lua`)
- Klon `Rigs.ThrowRigR15` bila ada, kalau tidak pakai `Rigs.PullUpRig` (rig R15 lengkap, sudah dipakai di training).
- Pegangan makanan memakai `RightHand` (+ `RightGripAttachment`) alih-alih `Right Arm`.
- Trail ayunan lengan dipindah dari `ThrowRig["Right Arm"]` ke `RightHand`.
`ThrowRig` R6 tidak dihapus (dipakai sebagai sumber Trail). Tidak ada perubahan gameplay, kamera, atau marker.

## Cek di Studio setelah patch
- Tinggi rig saat `PivotTo(launchPosition + (0,3,0))`: HRP R15 bisa sedikit lebih rendah/tinggi dari R6.
- Posisi makanan di tangan (offset pegangan dituning untuk lengan R6).
- Kamera `Smash`/`Throw` aktif (marker ada di klip: Smash 0.133 & 0.6, Throw 0.983).
