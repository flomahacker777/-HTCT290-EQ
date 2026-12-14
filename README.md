# HT-CT290 EQ

Android audio equalizer with presets tuned as starting points for the Sony HT-CT290 soundbar.

## Presets

- HT-CT290 Hi-Fi
- Bass Control
- Soft Vocal
- Studio Flat
- Night
- Energy
- Manual 10-band EQ with 0.5 dB steps and configurable headroom

## Download

The first successful Android debug build is available from [GitHub Actions](https://github.com/flomahacker777/-HTCT290-EQ/actions/runs/49276782206).

Open **Artifacts** and download `HTCT290-EQ-debug`. The ZIP contains `app-debug.apk`. Artifacts are retained for 30 days.

## Build

Every push to `main` triggers GitHub Actions. The workflow installs Android SDK 36, verifies and restores the source archive, builds the APK with JDK 17 and Gradle 9.6, and uploads the result.

## Android audio limitation

The app requests Android's global output audio effect using audio session 0. Android deprecates this route, and device firmware/audio HAL may deny control or not apply it to all apps. On Xiaomi HyperOS, compatibility must be verified on the actual device. The app reports failures rather than pretending the effect is active.

## Project sources

The original Android Studio project archive is stored as base64 blocks in `source/zip*.b64` and restored by the workflow before compilation.
