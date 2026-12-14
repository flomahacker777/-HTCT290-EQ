# HT-CT290 EQ — Android

Android system equalizer with conservative listening profiles for the Sony HT-CT290 and a manual 10-band control surface.

## Profiles in v1.1.0

- **Hi-Fi Balance** — restrained low-end cleanup, natural mids and a gentle presence lift.
- **Reference** — flat control profile for level-matched A/B comparisons.
- **Vocal Detail** — clearer voices without an aggressive treble shelf.
- **Warm & Smooth** — softened upper mids and treble for long listening.
- **Sub Control** — reduces deep bass and mid-bass energy.
- **Low Volume** — modest bass/presence contour for quiet playback.
- **Custom** — 10 adjustable control points from 32 Hz to 16 kHz, in 0.5 dB steps.

The response graph shows the EQ correction being requested. It is **not** a microphone measurement of the soundbar or the room.

## Clipping headroom

When a profile contains positive EQ gain, the app calculates attenuation from the highest boost plus the selected safety margin. Flat and cut-only curves are not turned down by an arbitrary fixed amount. This helps keep A/B comparisons closer in loudness.

## Download

The latest successful Android build is available under **Actions → Android APK → Artifacts**:

https://github.com/flomahacker777/-HTCT290-EQ/actions

Download `HTCT290-EQ-debug` and extract `app-debug.apk`. Artifacts are retained for 30 days. Push a tag such as `v1.1.0` to publish a GitHub Release.

## Technical limits

- The app uses Android `Equalizer` and requests the global output mix via audio session 0. Android marks attaching insert effects to session 0 as deprecated; device firmware may refuse control or may not apply it to every output.
- The number and centre frequencies of actual EQ bands are supplied by the device audio driver. The app interpolates the 10-point user curve to those driver bands; this is not a full parametric EQ with adjustable Q.
- Presets are cautious starting points, not measured calibration for a particular room, subwoofer level, listening distance or soundbar placement. For music, begin with the HT-CT290's Music sound mode and a neutral subwoofer setting, then compare at matched loudness.

## Build

Every push to `main` triggers GitHub Actions. The workflow installs Android SDK 36, verifies and restores the source archive, applies the audiophile tuning patch, builds with JDK 17 / Gradle 9.6, and uploads the debug APK.

The original Android Studio project is stored as base64 blocks in `source/zip*.b64` and reconstructed in the workflow. The tuning changes are maintained in `patches/apply_audiophile.py`.
