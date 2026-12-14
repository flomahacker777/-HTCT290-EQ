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

## Build

GitHub Actions builds a debug APK on every push to `main`.

Open **Actions → Android APK → latest successful run → Artifacts** and download `HTCT290-EQ-debug`.

Push a tag such as `v1.0.0` to publish the same debug-signed APK as a GitHub Release.

## Android audio limitation

The app requests Android's global output audio effect using audio session 0. Android deprecates this route, and device firmware/audio HAL may deny control or not apply it to all apps. On Xiaomi HyperOS, compatibility must be verified on the actual device. The app reports failures rather than pretending the effect is active.

## Project

The original Android Studio project is stored in `HTCT290_EQ_Source.zip` and extracted in the GitHub Actions build before compilation.
