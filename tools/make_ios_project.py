#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build an iOS Xcode project for the game from the official Godot 4.5.1 iOS
export template (ios.zip), using the same placeholder substitution rules as
editor_export_platform_apple_embedded.cpp (4.5.1-stable).

Inputs:
  - ios_build/godot_ios_template/   (extracted ios.zip)
  - LiuxiaoyanAction-v58.pck        (repacked game data, Godot 4.5.1)
  - LiuxiaoyanAction-v58-Android-Native.apk (for the app icon)
Output:
  - ios_build/LiuXiaoyanAction/     (open .xcodeproj in Xcode / build with xcodebuild)
"""
import json
import os
import shutil
import sys
from PIL import Image

TPL = sys.argv[1] if len(sys.argv) > 1 else "ios_tpl"
APK = sys.argv[2] if len(sys.argv) > 2 else "game.apk"
PCK = sys.argv[3] if len(sys.argv) > 3 else "LiuxiaoyanAction-v58.pck"
OUT = sys.argv[4] if len(sys.argv) > 4 else "LiuXiaoyanAction"

BINARY = "LiuXiaoyanAction"
PKG_NAME = "刘晓艳行动"
BUNDLE_ID = "com.yg.liuxiaoyan.action"
TEAM_ID = "YOURTEAMID"          # 10 chars placeholder; replace with your Apple Team ID
MIN_IOS = "14.0"
SHORT_VERSION = "58"
VERSION = "58"

landscape = (
    "<string>UIInterfaceOrientationLandscapeLeft</string>\n"
    "<string>UIInterfaceOrientationLandscapeRight</string>"
)

TOKENS = {
    # pbxproj / plist / scheme / storyboard placeholders
    "$binary": BINARY,
    "$name": PKG_NAME,
    "$bundle_identifier": BUNDLE_ID,
    "$short_version": SHORT_VERSION,
    "$version": VERSION,
    "$min_version": MIN_IOS,
    "$signature": "????",
    "$team_id": TEAM_ID,
    "$default_build_config": "Release",
    "$export_method": "development",
    "$provisioning_profile_specifier_debug": "",
    "$provisioning_profile_specifier_release": "",
    "$provisioning_profile_specifier": "",
    "$provisioning_profile_uuid_release": "",
    "$provisioning_profile_uuid_debug": "",
    "$provisioning_profile_uuid": "",
    "$code_sign_style_debug": "Automatic",
    "$code_sign_style_release": "Automatic",
    "$code_sign_identity_debug": "Apple Development",
    "$code_sign_identity_release": "Apple Development",
    "$additional_plist_content": "",
    "$godot_archs": "arm64",
    "$linker_flags": "",
    "$targeted_device_family": "1,2",
    "$cpp_code": "",
    "$docs_in_place": "<false/>",
    "$docs_sharing": "<false/>",
    "$entitlements_full": "",
    "$required_device_capabilities": "",
    "$interface_orientations": landscape,
    "$ipad_interface_orientations": landscape,
    "$camera_usage_description": "",
    "$microphone_usage_description": "",
    "$photolibrary_usage_description": "",
    "$plist_launch_screen_name":
        "<key>UILaunchStoryboardName</key>\n<string>Launch Screen</string>",
    "$pbx_launch_screen_file_reference":
        '90DD2D9D24B36E8000717FE1 = {isa = PBXFileReference; fileEncoding = 4; '
        'lastKnownFileType = file.storyboard; path = "Launch Screen.storyboard"; '
        'sourceTree = "<group>"; };',
    "$pbx_launch_screen_copy_files":
        "90DD2D9D24B36E8000717FE1 /* Launch Screen.storyboard */,",
    "$pbx_launch_screen_build_phase":
        "90DD2D9E24B36E8000717FE1 /* Launch Screen.storyboard in Resources */,",
    "$pbx_launch_screen_build_reference":
        "90DD2D9E24B36E8000717FE1 /* Launch Screen.storyboard in Resources */ = "
        "{isa = PBXBuildFile; fileRef = 90DD2D9D24B36E8000717FE1 /* Launch Screen.storyboard */; };",
    "$launch_screen_image_mode": "scaleAspectFit",
    "$launch_screen_background_color":
        'red="0.0" green="0.0" blue="0.0" alpha="1"',
    "$pbx_locale_file_reference": "",
    "$pbx_locale_build_reference": "",
    "$swift_runtime_migration": "",
    "$swift_runtime_build_settings": "",
    "$swift_runtime_fileref": "",
    "$swift_runtime_binary_files": "",
    "$swift_runtime_buildfile": "",
    "$swift_runtime_build_phase": "",
    "$priv_collection": "",
    "$priv_tracking": "\t<key>NSPrivacyTracking</key>\n\t<false/>",
    "$priv_api_types": "\t<array>\n\t</array>",
    "$modules_buildfile": "",
    "$modules_fileref": "",
    "$modules_buildphase": "",
    "$modules_buildgrp": "",
    "$pbx_embeded_frameworks": "",
    "$additional_pbx_files": "",
    "$additional_pbx_frameworks_build": "",
    "$additional_pbx_frameworks_refs": "",
    "$additional_pbx_resources_build": "",
    "$additional_pbx_resources_refs": "",
    "$pbx_launch_image_usage_setting": "",
}

ORDERED_TOKENS = sorted(TOKENS.items(), key=lambda kv: -len(kv[0]))


def substitute(text: str) -> str:
    for token, value in ORDERED_TOKENS:
        text = text.replace(token, value)
    return text


def copy_substituted(src: str, dst: str) -> None:
    with open(src, "r", encoding="utf-8") as f:
        data = f.read()
    data = substitute(data)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="") as f:
        f.write(data)


def copy_binary_framework(src: str, dst: str) -> None:
    for base, _dirs, files in os.walk(src):
        for fn in files:
            if fn == "empty":
                continue
            s = os.path.join(base, fn)
            rel = os.path.relpath(s, src)
            d = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(s, d)


def make_app_icon(appicon_dir: str) -> None:
    import zipfile
    z = zipfile.ZipFile(APK)
    fg = Image.open(z.open("res/mipmap-xxxhdpi-v4/icon_foreground.png")).convert("RGBA")
    bg = Image.open(z.open("res/mipmap-xxxhdpi-v4/icon_background.png")).convert("RGBA")
    # background layer is a solid color layer; sample its corner
    r, g, b, a = bg.getpixel((2, 2))
    base = Image.new("RGB", (1024, 1024), (r, g, b) if (r, g, b) != (0, 0, 0) or a > 0 else (255, 255, 255))
    fg_big = fg.resize((1024, 1024), Image.LANCZOS)
    base.paste(fg_big, (0, 0), fg_big.split()[3])
    os.makedirs(appicon_dir, exist_ok=True)
    icons = [
        ("Icon-58", 58, "29x29", "2x"),
        ("Icon-87", 87, "29x29", "3x"),
        ("Icon-40", 40, "20x20", "2x"),
        ("Icon-60", 60, "20x20", "3x"),
        ("Icon-76", 76, "38x38", "2x"),
        ("Icon-114", 114, "38x38", "3x"),
        ("Icon-80", 80, "40x40", "2x"),
        ("Icon-120", 120, "40x40", "3x"),
        ("Icon-120-1", 120, "60x60", "2x"),
        ("Icon-180", 180, "60x60", "3x"),
        ("Icon-167", 167, "83.5x83.5", "2x"),
        ("Icon-152", 152, "76x76", "2x"),
        ("Icon-128", 128, "64x64", "2x"),
        ("Icon-192", 192, "64x64", "3x"),
        ("Icon-136", 136, "68x68", "2x"),
        ("Icon-1024", 1024, "1024x1024", "1x"),
    ]
    images = []
    for name, px, size, scale in icons:
        img = base.resize((px, px), Image.LANCZOS)
        img.save(os.path.join(appicon_dir, name + ".png"))
        images.append({
            "filename": name + ".png",
            "idiom": "universal",
            "platform": "ios",
            "size": size,
            "scale": scale,
        })
    with open(os.path.join(appicon_dir, "Contents.json"), "w", encoding="utf-8") as f:
        json.dump({"images": images, "info": {"author": "xcode", "version": 1}},
                  f, indent=2)

    # splash images: use the same game icon instead of the default Godot logo
    splash_dir = os.path.join(os.path.dirname(appicon_dir), "SplashImage.imageset")
    if os.path.isdir(splash_dir):
        base.resize((256, 256), Image.LANCZOS).save(os.path.join(splash_dir, "splash@2x.png"))
        base.resize((384, 384), Image.LANCZOS).save(os.path.join(splash_dir, "splash@3x.png"))


def main() -> int:
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)

    # walk the extracted ios.zip template
    for base, dirs, files in os.walk(TPL):
        for fn in files:
            src = os.path.join(base, fn)
            rel = os.path.relpath(src, TPL).replace(os.sep, "/")

            if rel == "data.pck":
                continue  # replaced by the real game pck
            if rel.startswith("libgodot.ios.debug.xcframework/"):
                continue
            if rel.startswith("libgodot.ios.release.xcframework/"):
                if rel.endswith("/empty"):
                    continue
                rel = rel.replace("libgodot.ios.release.xcframework",
                                  BINARY + ".xcframework", 1)
                dst = os.path.join(OUT, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
                continue
            if rel.startswith("MoltenVK.xcframework/"):
                if rel.endswith("/empty"):
                    continue
                dst = os.path.join(OUT, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
                continue

            rel = rel.replace("godot_ios", BINARY)
            dst = os.path.join(OUT, rel)

            if rel.endswith((".png", ".jpg", ".jpeg", ".ico")) or "_cl_" in rel:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
            else:
                copy_substituted(src, dst)

    # real game pack, named after the executable (binary_name.pck)
    shutil.copyfile(PCK, os.path.join(OUT, BINARY + ".pck"))

    # app icons
    make_app_icon(os.path.join(OUT, BINARY, "Images.xcassets", "AppIcon.appiconset"))

    # report leftovers
    leftovers = set()
    for base, _dirs, files in os.walk(OUT):
        for fn in files:
            p = os.path.join(base, fn)
            if not fn.endswith((".pck", ".png", ".a", ".jpg", ".jpeg", ".ico")):
                try:
                    txt = open(p, "r", encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                import re
                for m in re.findall(r"\$[a-z_]+\b", txt):
                    leftovers.add(m)
    print("OUT:", OUT)
    print("LEFTOVER_TOKENS:", sorted(leftovers) if leftovers else "none")
    print("PCK:", os.path.join(OUT, BINARY + ".pck"),
          os.path.getsize(os.path.join(OUT, BINARY + ".pck")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
