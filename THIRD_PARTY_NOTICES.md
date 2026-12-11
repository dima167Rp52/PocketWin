# Third-party notices

PocketWin's first Android build downloads and builds the existing Winlator source tree from:

- https://github.com/dima167Rp52/winlator
- Android application source submodule: https://github.com/brunodev85/winlator-app

The Winlator source repository includes an LGPL-2.1 license. Its application source also contains its original license and third-party notices. Wine, Box86/Box64, Mesa, DXVK, VKD3D, Vortek, Gladio and other components retain their own upstream licenses. See the checked-out engine's `LICENSE`, `.gitmodules`, README and component directories for the complete notices.

PocketWin keeps the upstream application namespace and native package paths unchanged in this first build to avoid breaking hard-coded engine paths. Only the visible app label is changed by the build script.
