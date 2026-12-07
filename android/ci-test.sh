#!/bin/sh
# Installs the debug APK on the running emulator, launches it and collects evidence into out/<name>
N="$1"; OUT="out/$N"; mkdir -p "$OUT"
adb wait-for-device
adb shell pm list packages > "$OUT/packages.txt"
grep -iE "chrome|browser|webview" "$OUT/packages.txt" > "$OUT/browsers.txt" || true
adb install -r android/app/build/outputs/apk/debug/app-debug.apk > "$OUT/install.txt" 2>&1
adb logcat -c
adb shell am start -W -n tj.oshpaz.app/com.google.androidbrowserhelper.trusted.LauncherActivity > "$OUT/start.txt" 2>&1
sleep 30
adb exec-out screencap -p > "$OUT/screen.png"
adb shell dumpsys activity activities | grep -E "ResumedActivity|mFocusedApp" > "$OUT/top.txt" 2>&1 || true
adb logcat -d > "$OUT/logcat.txt"
grep -n -A 40 "FATAL EXCEPTION" "$OUT/logcat.txt" > "$OUT/crash.txt" || echo "no crash" > "$OUT/crash.txt"
grep -iE "oshpaz|androidbrowserhelper|TwaLauncher|LauncherActivity|CustomTabs" "$OUT/logcat.txt" | tail -80 > "$OUT/app-log.txt" || true
echo "== RESULT $N"; echo "browsers: $(tr '\n' ' ' < "$OUT/browsers.txt")"; echo "top:"; cat "$OUT/top.txt"
echo "crash:"; head -30 "$OUT/crash.txt"; echo "app log:"; tail -25 "$OUT/app-log.txt"
cp "$OUT/screen.png" "out/screen-$N.png"
exit 0
