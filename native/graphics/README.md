# N1 native graphics diagnostic

The optional `gd1_graphics` target links SDL2 and desktop OpenGL. It opens an
SDL window and obtains a real compatibility context. A plain run clears a
two-color procedural pattern. When a caller supplies decoded, tightly
packed RGBA8 data, it verifies exact texture upload by reading it back,
draws an aspect-fit alpha-blended quad, and checks screen pixels against the
input and background. The renderer never opens the APK or chooses assets.

Run the graphics-enabled N1 executable with a finite frame count for
automation. On Linux, the verified no-display path uses Mesa software GL:

```sh
SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  ./build/gd_native_n1 --apk "$APK" --frames 3
```

Use the executable name and resource flags from the main native README for
your build. An interactive run (`frames=0`) stays open until Escape or
window close. Only Linux has been exercised; SDL2's offscreen driver and
desktop GL support depend on the installed build. Neither path initializes
Cocos or renders the game's scenes.
