# Where the keyboard's data comes from

This fork serves the light, per-language files from its own repositories, and
keeps the heavy optional model downloads out of the app. Nothing here changes
what the app bundles — only where the optional downloads are fetched from.

## Bundled in the APK (no internet needed)

Everything under `app/src/main/assets/` ships inside the app:

- **Layouts** for 4,181 keyboard layouts across 1,556 languages
- **Dictionaries** for the languages that ship pre-installed
- **Emoji** data, **input methods** (varnam, avro, nikud and more),
  **sequence rules**, **phone formats**, **holidays**, **help packs**
- The **licence texts** of every library the app builds on
  (`assets/licenses/`)

Typing — prediction, autocorrect, glide — never touches the network. The
engine has no network code at all.

## Served from this fork's repositories

Downloaded on demand, from copies this project controls:

| What | Repository |
| ---- | ---------- |
| Word lists, n-gram packs, dictionaries, vocab packs, layout fonts | `htghuzaifa/wmkeyboard-data` |
| The add-on catalogue and the Noto emoji font | `htghuzaifa/wmkeyboard-addon-repository` |
| Key sounds | `htghuzaifa/wmkeyboard-monkeytype-sounds` |
| Community themes and layouts | `htghuzaifa/wmkeyboard-community-addons` |

Each of these is a fork of the upstream data repository, so a download can
always be traced back to the source it came from. Files are pinned by
SHA-256: a fork, a mirror or the user's own copy are all held to the same
check.

## Optional model downloads (upstream, on purpose)

The large optional models — speech recognition, on-device LLMs, OCR,
translation, image generation — are multi-gigabyte **GitHub release assets**.
GitHub does not copy releases when a repository is forked, and the app
deliberately stays a normal-sized download rather than mirroring them.

So those stay on the upstream release they are published on
(`wasi-master/wmkeyboard-data`, the `models` / `translations` / `natives`
tags). Every one of these is:

- **optional** — the app is complete without any of them,
- **pinned** — each file is verified by its SHA-256 wherever it comes from,
- **replaceable** — the F-Droid build's Servers screen can point the model
  repository anywhere else, and
- **importable from files** — every model screen has an offline import row,
  and the on-device LLM takes any `.litertlm`, `.task` or **GGUF** file. The
  AI tools also speak to Ollama, LM Studio and any OpenAI-compatible server,
  including one on the phone itself.

A user who wants a model can download it in any browser, from anywhere, and
drop it in — the app checks the file, not the address.

## Credit

The data repositories this fork serves from are copies of Wasi Master's
work ([wmkeyboard-data](https://github.com/wasi-master/wmkeyboard-data) and
the add-on, sound and community repositories), and the model releases remain
published by the upstream project. See [NOTICE](../NOTICE) for the licence
notices that travel with the original work.
