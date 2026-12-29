# Build the Windows playtest

The Windows x86 and Linux i386 executables share a source patch. This guide uses the 32-bit MinGW-w64 POSIX toolchain from Linux. The Windows game is a local playtest. It builds with netplay and OSC disabled. The optional Shadow Lady runtime is specific to the Linux build.

Use CMake, Ninja, Git, Python 3, GNU tar and the i686 MinGW-w64 GCC, G++ and binutils programs on your PATH. These include `i686-w64-mingw32-gcc-posix`, `i686-w64-mingw32-g++-posix` and `i686-w64-mingw32-windres`. The release used GCC 13.2 and the [SDL 3.4.2 MinGW development kit](https://github.com/libsdl-org/SDL/releases/download/release-3.4.2/SDL3-devel-3.4.2-mingw.tar.gz).

Start at the root of the expansion repository or inside the ZIP’s `source` directory. Use a fresh destination and put the SDL archive in the current folder.

```bash
set -eu
EXPANSION="$PWD"
echo "7b8f0c5453ea68e7afc6bacb79c44b8492aa312fce712fb3be5a7b3ada393cb2  SDL3-devel-3.4.2-mingw.tar.gz" | sha256sum -c -
tar -xzf SDL3-devel-3.4.2-mingw.tar.gz
export SDL_PREFIX="$EXPANSION/SDL3-3.4.2/i686-w64-mingw32"
git clone https://github.com/djultra64/UMVC2.git umvc2-win
cd umvc2-win
git switch --detach 409c70a8f33be96558654f9094ad779492d79cf1
git apply --check "$EXPANSION/linux/native/umvc2.patch"
git apply "$EXPANSION/linux/native/umvc2.patch"
cmake -S ports -B build-win -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE="$EXPANSION/windows/mingw.cmake" \
    -DCMAKE_PREFIX_PATH="$SDL_PREFIX" -DCMAKE_BUILD_TYPE=Release \
    "-DCMAKE_C_FLAGS=-ffile-prefix-map=$EXPANSION/=" \
    "-DCMAKE_CXX_FLAGS=-ffile-prefix-map=$EXPANSION/=" \
    -DMVC2_VERSION=2.12 -DMVC2_NETPLAY=OFF -DMVC2_OSC=OFF
cmake --build build-win --target umvc2
cp "$SDL_PREFIX/bin/SDL3.dll" build-win/
cp "$(i686-w64-mingw32-gcc-posix -print-file-name=libwinpthread-1.dll)" build-win/
i686-w64-mingw32-objdump -p build-win/umvc2.exe | grep 'DLL Name'
```

Copy the matching `Play.cmd`, `umvc2.cfg` and `guests` folder from the [Windows release](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/linux-twelve-2-12/umvc2-expansion-windows-x86.zip) into `build-win`. Start **Play.cmd** in Windows and use your own game data. The PE header timestamp and checksum may change when you rebuild. Use the published ZIP checksum to verify the downloaded package.

The port comes from [djultra64/UMVC2](https://github.com/djultra64/UMVC2), based on the work of [gibletto and contributors](https://github.com/gibletto/mvc2-naomi-dc).
