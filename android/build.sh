#!/bin/sh
# Builds the Apex Line GP Android app with the Ubuntu packaged Android tools
# (aapt2, dalvik-exchange, zipalign, apksigner) and the JDK. No Gradle needed.
#   KEYSTORE=... KEYPASS=... VERSION_CODE=1 VERSION_NAME=1.0 sh build.sh
# Output: out/apex-line-gp.apk (to install and test) and out/apex-line-gp.aab (for Google Play)
set -e
cd "$(dirname "$0")"
SDK=/usr/lib/android-sdk/platforms/android-23/android.jar
[ -f "$SDK" ] || SDK=$(ls /usr/lib/android-sdk/platforms/*/android.jar | head -1)
VC=${VERSION_CODE:-1}; VN=${VERSION_NAME:-1.0}; MIN=24; TARGET=36
: "${KEYSTORE:?set KEYSTORE}"; : "${KEYPASS:?set KEYPASS}"
rm -rf build out; mkdir -p build/classes build/gen out

LINK="-I $SDK --manifest AndroidManifest.xml -A assets --min-sdk-version $MIN --target-sdk-version $TARGET --version-code $VC --version-name $VN --auto-add-overlay"
aapt2 compile --dir res -o build/res.zip
aapt2 link $LINK -o build/base.apk --java build/gen build/res.zip
aapt2 link $LINK --proto-format -o build/proto.zip build/res.zip

javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath "$SDK" -d build/classes $(find src build/gen -name '*.java')
dalvik-exchange --dex --min-sdk-version=$MIN --output=build/classes.dex build/classes

# ---- APK: binary resources + dex, aligned and signed
cp build/base.apk build/unsigned.apk
(cd build && zip -q -j unsigned.apk classes.dex)
zipalign -p -f 4 build/unsigned.apk build/aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KEYPASS" --ks-key-alias upload --out out/apex-line-gp.apk build/aligned.apk
apksigner verify out/apex-line-gp.apk

# ---- AAB: proto resources rearranged into the bundle layout, signed with jarsigner
rm -rf build/aab && mkdir -p build/aab/base/manifest build/aab/base/dex
(cd build/aab/base && unzip -q ../../proto.zip)
mv build/aab/base/AndroidManifest.xml build/aab/base/manifest/AndroidManifest.xml
cp build/classes.dex build/aab/base/dex/classes.dex
# BundleConfig { bundletool { version: "1.15.6" } }
printf '\012\010\022\0061.15.6' > build/aab/BundleConfig.pb
(cd build/aab && rm -f ../app.aab && zip -q -r -X -D ../app.aab BundleConfig.pb base)
jarsigner -keystore "$KEYSTORE" -storepass "$KEYPASS" -keypass "$KEYPASS" -sigalg SHA256withRSA -digestalg SHA-256 -signedjar out/apex-line-gp.aab build/app.aab upload >/dev/null
jarsigner -verify out/apex-line-gp.aab | tail -1
ls -la out
