# Things to hold

Put in a hand with `"hold": {"kind": ..., "model": "<file>.glb", "length": <metres>}`; the `.json` beside each gives its axes
(`forward`: where it points from the end held) and, for a hafted thing, `grip_at` (where the fist closes, a share of its length from that
end). A sword's fist is found from the model: halfway between the pommel and the crossguard (its widest slice).

| file | `kind` | a length to start from (m) | made by | license |
|---|---|---|---|---|
| `pistol.glb` - held in both hands; `pistol.json` marks its muzzle | `pistol` | 0.19 | Tripo, from words | MIT, as the repo |
| `dagger.glb` | `sword` | 0.3 | Quaternius | CC0 |
| `short-sword.glb` | `sword` | 0.5 | Quaternius | CC0 |
| `long-sword.glb` | `sword` | 0.75 | Quaternius | CC0 |
| `katana.glb` | `sword` | 0.7 | Quaternius | CC0 |
| `axe.glb` (`grip_at` 0.18) | `sword` | 0.55 | Quaternius | CC0 |
| `club.glb` (`grip_at` 0.15) | `sword` | 0.55 | Quaternius | CC0 |
| `spear.glb` (`grip_at` 0.38) | `sword` | 1.1 | Quaternius | CC0 |

Quaternius's: [Low Poly Medieval Weapons](https://opengameart.org/content/low-poly-medieval-weapons) (CC0), each OBJ converted to GLB with
its texture and normals. Every one is held as a `sword` (the hand closes on it, it is kept out of the body on a walk); the lengths are
for a grown figure - smaller for a chibi (the chibi knight's short sword: 0.5 on a figure counted 1.7 m).
