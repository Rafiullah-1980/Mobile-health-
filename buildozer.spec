[app]
title = Mobile Health Monitor
package.name = healthmonitor
package.domain = org.example
source.dir = .
source.include_exts = py
version = 0.1
requirements = python3,kivy,plyer,pyjnius
orientation = portrait
android.permissions = POST_NOTIFICATIONS
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.ndk = 25b
android.sdk_path = /home/runner/android-sdk
android.skip_update = True
android.accept_sdk_license = True
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 0
