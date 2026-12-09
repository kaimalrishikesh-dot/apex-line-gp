# Apex Line GP for Android

A small native app that shows the live game from GitHub Pages full-screen, so every
update to the website reaches the app without a new Play Store release. On a first
launch with no connection it falls back to a bundled offline copy of the game.

## Build

Needs Ubuntu's Android packages and a JDK, no Gradle:

    sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 openjdk-17-jdk zip
    cp ../download/apex-line-gp.html assets/offline.html
    KEYSTORE=/path/to/upload-keystore.jks KEYPASS=... VERSION_CODE=1 VERSION_NAME=1.0 sh build.sh

Output: `out/apex-line-gp.apk` (to install and test) and `out/apex-line-gp.aab` (for Google Play).
Raise `VERSION_CODE` for each new Play Store upload. The signing key is never stored in this repository.
