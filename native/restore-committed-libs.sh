#!/usr/bin/env bash
# Restores every committed native library after build-fdroid-libs.sh (called
# from the F-Droid recipe's build step, after it; see fdroid/README.md).
#
# The reference build recompiles each gate from source, and the build server's
# toolchain drifts run to run (a rolling image tag, apt-get dist-upgrade
# inside it, fdroidserver cloned at master), so WHICH rebuilds come out
# byte-identical to the committed libraries is luck: one release matched
# Numbat and the plugin interpreter but not Harper and the Divvun pair, and
# the release six hours later matched the reverse. Native delivery pins by
# hash into a data repository this fork does not publish to, so every pin
# must be the committed bytes that repository holds.
#
# Only files git tracks under a jniLibs directory are restored: the scanner's
# deletions and the rebuilds' overwrites are undone, and the prebuild seds
# (which touch no jniLibs file) keep their effect. Nothing else in the tree
# changes. The from-source build still runs — this runs after it, so a
# scanner looking for built-from-source evidence still finds it. Drop this
# call when this fork publishes its own data repository.
set -euo pipefail

cd "$(dirname "$0")/.."
mapfile -t files < <(git ls-files '*jniLibs*')
if [ "${#files[@]}" -eq 0 ]; then
    echo "no committed native libraries found" >&2
    exit 1
fi
# ls-files prints tracked paths; checkout restores exactly those (a path the
# scanner deleted comes back, one still at HEAD is a no-op).
git checkout -- "${files[@]}"
echo "restored ${#files[@]} committed native libraries"
