# Local R21 conversion

After following the [native patch instructions](../../linux/native/README.md), set `MOD` to the original private mod directory and `REFERENCE` to the directory containing the reference packs. From the patched Linux checkout, use Python 3.11+ with the private mod folder (including its original tools and roster-v10r21 directory). No installed game, emulator or network is needed. The converter uses the original disc reader, codecs and selection parser, and adapts the existing private DAT and ART packers. Only use a trusted source for these Python modules.

```sh
python3 -B -m tools.r21_import --native "$MOD" --out build/r21 \
  --zero-name "$REFERENCE/zero.art" --compare "$REFERENCE"
python3 -B -m tools.r21_import --native "$MOD" --out build/r21 --fighter terry
```

The default selects all nine guests. Use `--help` for names. Only Zero requires `--zero-name`. Supply either the original name.vq565 or the exact reference zero.art. In the second case only its 16,384-byte lettering region is reused, so that texture is not an independent reconstruction. All other textures come from R21. The optional comparison reads both local reference files per selected fighter. The SHA-256 checks in targets.json apply even without comparison.

Use a dedicated directory under ignored build/. The converter verifies the R21 track, stages one batch, then replaces files individually only after all selected fighters pass. It refuses different existing DAT/ART files. Use a fresh output directory for experiments. Keep these private files out of Git. No automatic installation. The Linux build still needs its own local inputs.

DAT output retains the 14 host parts, including the fixed CPU tables. It drops SH-4 executable tails and excess grip data. Rock uses the external boot sprites and SNKCPU animations. Presentation pointers beyond the normal animation section are rebased. Every cell is decompressed for validation. A file match is not proof that the actor callbacks or battle mechanics work.
