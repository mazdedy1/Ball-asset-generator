# Diagnosis: kenapa animasi user tidak R15

Dibaca langsung dari `src/` dan `world/World.rbxl` (11.zip).

| Bagian | Rig | Klip | Masalah |
|---|---|---|---|
| Throw (`ThrowController`) | `Rigs.ThrowRig` = **R6** (`Torso`, `Right Arm`, `Right Hip`, Humanoid `RigType 0`) | `Animations.Throw`: pose `HumanoidRootPart > Torso > {Right Arm, Left Arm, Head, Right Leg, Left Leg}` = **R6**, 75 keyframe, 1.2333 s, marker `Smash` 0.133, `Smash` 0.6, `Throw` 0.983 | rig dan klip R6 di game R15 |
| PullUp (`TrainingVisuals`) | `Rigs.PullUpRig` = R15 | `Animations.PullUp`: R15 (`LowerTorso`, `UpperTorso`, `LeftUpperArm`, ...), 9 keyframe, 0.6667 s, loop | sudah R15 |
| ID terdaftar (`Config/AnimationIds.lua`, `Player`) | - | Throw `123603004278093` (Length 1), PullUp `98924725826219` (Length 2) | placeholder kosong (semua pose identitas) dengan root `Root > HumanoidRootNode`, tanpa marker; menimpa klip asli karena `GetThrowId/GetPullUpId` memakai ID bila ada |
| Footballer (`Config/FootballAssets.lua`, `Animations`) | - | Idle `81681694641932`, Walk `75231696476193`, Attack `124079496209970` | placeholder yang sama (kosong) |

Akibat tambahan: tanpa marker `Smash`/`Throw`, `ThrowController` hanya menunggu timeout, sehingga kamera/debu/getar tidak terpicu.

Catatan lain yang ditemukan (tidak diubah): `GameplayService` memanggil `RigDresser.PrepareRig(RigDresser, rig)`;
`PrepareRig` adalah method (`self` = rig), jadi panggilan itu mengenai tabel `RigDresser`, gagal, dan ditelan `pcall`.
