# PocketWin

PocketWin is an Android ARM64 build for running compatible Windows applications.

## First prototype

The first APK is built from the Winlator engine in [dima167Rp52/winlator](https://github.com/dima167Rp52/winlator), which uses Wine and Box86/Box64 to run Windows software on Android. PocketWin applies its own app name and Android package ID while retaining the engine's Java namespace.

This is a real compatibility layer, not a fake button that merely opens an EXE file. It still cannot run every Windows program: compatibility depends on the app, Android device, CPU/GPU and drivers.

## Build and download

GitHub Actions builds the APK automatically when a commit is pushed to `main`. You can also start it manually:

1. Open the **Actions** tab.
2. Select **Build PocketWin**.
3. Press **Run workflow**.
4. When the build succeeds, open the run and download **PocketWin-Android-ARM64** from Artifacts.
5. Extract the ZIP and install `PocketWin-debug.apk` on an ARM64 Android device.

The APK is a debug build. GitHub Actions artifacts are kept for 14 days.

## Run an EXE

1. Copy the `.exe` file to the Android device's **Downloads** folder.
2. Open PocketWin and finish its first-time system-file setup.
3. Create a Wine container.
4. Open that container's file manager and open drive **D:** (the Android Downloads folder).
5. Tap the EXE file. PocketWin opens the container display and asks Wine to run it.

This uses the engine's existing file manager and Run action. It is not yet a separate one-screen file-upload launcher.

**First launch note:** PocketWin installs and unpacks its Wine system files the first time it starts. That one-time setup can be slow on a slower device or storage. Later launches should reuse the installed files unless a system update is required. Increasing the GPU-memory limit does not speed up this extraction.

## Device limits and compatibility

- This build targets **ARM64 (arm64-v8a)** and Android 8.0 or newer.
- PocketWin uses Android package ID `com.pocketwin`, separate from the upstream Java namespace `com.winlator`.
- **20 GB is an optional GPU-memory limit/display value in the DXVK, Turnip, Vortek and WineD3D settings.** It does not add physical RAM or VRAM to the Android device. The default automatic value is safer and uses the memory actually exposed by the device/driver.
- **System RAM and storage are hardware-limited.** Wine system files and containers use additional storage, and Windows programs may need more memory than the device has. We have not verified a 20 GB physical-memory configuration.
- Windows x86/x64 compatibility does not mean every game will work or perform well. GPU support, graphics drivers and the device's CPU matter.

## Minecraft Java Edition

Minecraft Java Edition is a Java game, not a normal Windows EXE. This first build is the Windows-program runner; a dedicated Java runtime/launcher path will need to be added and tested separately.

## Licensing

The PocketWin-specific build script and project documentation are covered by the MIT License in this repository. The Android execution engine is fetched from the Winlator source repository and remains under its original LGPL-2.1 license and the licenses of its other components. The MIT License does not replace or relicense third-party code.
