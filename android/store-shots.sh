#!/bin/sh
# Real screenshots of the app for the Google Play listing (no demo data): out/store-N.png
OUT=out; mkdir -p "$OUT"
adb wait-for-device
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
adb shell settings put system screen_off_timeout 1800000
adb shell am start -W -n tj.oshpaz.app/.MainActivity; sleep 50
adb exec-out screencap -p > "$OUT/store-1.png"
adb shell input swipe 540 1700 540 700 600; sleep 4
adb exec-out screencap -p > "$OUT/store-2.png"
adb shell am start -W -a android.intent.action.VIEW -d "https://oshpaz.pages.dev/about" -n tj.oshpaz.app/.MainActivity; sleep 35
adb exec-out screencap -p > "$OUT/store-3.png"
i=4
for n in 1 2 3 4 5 6 7 8; do
  adb shell input swipe 540 1800 540 600 700; sleep 4
  adb exec-out screencap -p > "$OUT/store-$i.png"; i=$((i+1))
done
adb shell wm size > "$OUT/size.txt"; ls -la "$OUT"
