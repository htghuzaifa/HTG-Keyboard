<p align="center">
  <img src=".github/media/htg-logo.png" width="160" alt="HTG Keyboard logo">
</p>

<h1 align="center">HTG Keyboard</h1>

<p align="center">
  An open source, privacy-first Android keyboard.<br>
  Prediction, glide typing, 4,000+ layouts, an 89-tool toolbox — all running on your phone, never on a server.
</p>

<p align="center">
  <a href="https://github.com/htghuzaifa/HTG-Keyboard/releases/latest"><img src="https://img.shields.io/github/v/release/htghuzaifa/HTG-Keyboard?style=flat-square&label=Release&color=3DDC84&logo=android&logoColor=white" alt="Latest release"></a>
  <a href="https://github.com/htghuzaifa/HTG-Keyboard/releases"><img src="https://img.shields.io/github/downloads/htghuzaifa/HTG-Keyboard/total?style=flat-square&label=Downloads&color=6C5CE7" alt="Downloads"></a>
  <a href="https://github.com/htghuzaifa/HTG-Keyboard/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/htghuzaifa/HTG-Keyboard/ci.yml?style=flat-square&label=CI&logo=githubactions&logoColor=white" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL_v3-1f6feb?style=flat-square" alt="AGPL-3.0 license"></a>
</p>

<p align="center">
  <a href="https://github.com/htghuzaifa/HTG-Keyboard/releases/latest"><b>Download</b></a> ·
  <a href="#features">Features</a> ·
  <a href="#install">Install</a> ·
  <a href="#build-it-yourself">Build</a> ·
  <a href="#acknowledgements">Acknowledgements</a>
</p>

---

> ## **Acknowledgements**
>
> ### **Built on the work of [Wasi Master](https://github.com/wasi-master)**
>
> **HTG Keyboard** is a fork of **[WM Keyboard](https://github.com/wasi-master/wmkeyboard)**, created by
> **[Wasi Master](https://github.com/wasi-master)**. **Every feature, every layout, every dictionary and
> the whole typing engine were built by them.** This repository carries that work forward under a new
> name, with updates served from here.
>
> **Wasi Master's MIT notice and copyright line are preserved intact in [NOTICE](NOTICE) and in the
> app's About screen. The fork is licensed under the AGPL-3.0.** If you like this keyboard,
> the credit is theirs.

---

## Features

- **Typing that stays on your phone.** Prediction, autocorrect and glide typing with no network
  code in the engine. Works identically in airplane mode.
- **1,556 languages, 4,181 layouts.** Type the way it sounds: `ami valo achi` → আমি ভালো আছি,
  `namaste` → नमस्ते, `nihao` → 你好. Phonetic input for Bangla (Avro), Hindi, Urdu, Tamil, Telugu,
  Vietnamese Telex and more, plus CJK composers and Keyman import.
- **An 89-tool toolbox** one tap behind the keyboard: clipboard with history, snippets, calculator,
  unit and currency conversion, on-device translate, dictionary, text scanner, QR codes, notes,
  voice typing with offline Whisper, and more.
- **Emoji, GIFs and stickers.** Semantic emoji search in 126 languages, sticker packs from your own
  photos, WhatsApp/Signal/Telegram pack import.
- **Themes.** A full theme editor, Material You, AMOLED, 49 built-in themes.
- **No ads, no analytics, no account.** Nothing is sent anywhere by typing. Every tool that touches
  the network says so and stays off until you open it.

## Install

Get the APK from the [latest release](https://github.com/htghuzaifa/HTG-Keyboard/releases/latest)
— pick `arm64-v8a` for almost any phone made since 2017, or the universal APK. Needs Android 7.0+.

<a href="https://github.com/htghuzaifa/HTG-Keyboard/releases/latest"><img src="https://user-images.githubusercontent.com/663460/26973090-f8fdc986-4d14-11e7-995a-e7c5e79ed925.png" alt="Get the APK from GitHub" height="72"></a>

Three builds exist: **Standard** (GitHub, what the link above gives you), **F-Droid** (no Google
libraries) and **Offline** (no internet permission at all). See the
[releases page](https://github.com/htghuzaifa/HTG-Keyboard/releases) for all of them.

## Builds

| | Standard | F-Droid | Offline |
|---|:---:|:---:|:---:|
| Where | GitHub | F-Droid | GitHub |
| Google libraries | ML Kit, LiteRT | none | ML Kit, LiteRT |
| Feature libraries | downloaded on first use | downloaded once allowed | in the APK |
| Internet permission | ✓ | ✓ | |

Everything about typing, prediction, themes, languages and privacy is identical in all three.

## Build it yourself

You need a JDK 17+ and the Android SDK (compileSdk 37). Then:

```bash
./gradlew assembleEnDebug        # English UI, debug build
./gradlew unitTests              # the whole test suite
```

The [full documentation](https://wmkeyboard.pages.dev) — written and maintained by the original
author — covers every screen, tool and file format in detail, and applies to this fork unchanged.

## Contributing

Bug reports and feature requests: [issues](https://github.com/htghuzaifa/HTG-Keyboard/issues).
Questions and ideas: [discussions](https://github.com/htghuzaifa/HTG-Keyboard/discussions).
For code, run `./gradlew unitTests` before opening a PR.

## Acknowledgements

We stand on the work of others, and we say so plainly:

- **[Wasi Master](https://github.com/wasi-master)** — **the original creator and author of
  [WM Keyboard](https://github.com/wasi-master/wmkeyboard)**, of which this project is a fork.
  **The app, the docs site and the [data repository](https://github.com/wasi-master/wmkeyboard-data)
  are their work.** This fork exists because of that work, and the credit for everything the
  keyboard does belongs first to them.
- The many open source projects the keyboard builds on: [Harper](https://github.com/Automattic/harper),
  [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [llama.cpp](https://github.com/ggml-org/llama.cpp),
  [Bergamot](https://github.com/browsermt/bergamot-translator), [Tesseract](https://github.com/tesseract-ocr/tesseract),
  [zxing-cpp](https://github.com/zxing-cpp/zxing-cpp), [librime](https://github.com/rime/librime),
  [Mozc](https://github.com/google/mozc), [Keyman](https://keyman.com), [LuaJ](https://github.com/luaj/luaj),
  [Noto](https://notofonts.github.io/) fonts and more — the in-app About screen and
  [`app/src/main/assets/licenses/`](app/src/main/assets/licenses/) carry each one's licence.
- Logo: HTG Interactive.

## License

**This repository is licensed under the GNU Affero General Public License v3.0 or later — see
[LICENSE](LICENSE).**

WM Keyboard, by Wasi Master, is MIT-licensed. Their notice is preserved verbatim in
[NOTICE](NOTICE) and in the app's About screen, attached to the code it covers, so the
original terms and credit stay with the work this fork is built on.
