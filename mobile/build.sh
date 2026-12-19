#!/usr/bin/env bash
# Construit, teste et signe multiACE Bridge Mobile sans Gradle ni Android Studio.
# D'après le build.sh de U1 Home (fustvmax-png/u1-home, AGPL-3.0).
#
# Outils : JDK 17 + plateforme Android 35 + build-tools 35.0.0. Sur GitHub Actions, ceux du runner
# ($ANDROID_HOME) ; ailleurs, téléchargés dans $TOOLCHAIN_DIR s'ils manquent.
# Moteur de tranchage : la bibliothèque native de « Your One Slicer for Android » v5.0.15 (AGPL-3.0),
# prise telle quelle dans l'APK de sa release et vérifiée par son empreinte SHA-256.
# Signature : KEYSTORE (fichier) + KEYSTORE_PASS (variable d'environnement, jamais dans le dépôt).
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLCHAIN_DIR="${TOOLCHAIN_DIR:-$HOME/.bridge-mobile-toolchain}"
VERSION_NAME="$(tr -d ' \r\n' < "$PROJECT_DIR/VERSION")"
IFS=. read -r V_MAJ V_MIN V_PAT <<< "$VERSION_NAME"
VERSION_BASE=$(( ${V_MAJ:-0} * 10000 + ${V_MIN:-0} * 100 + ${V_PAT:-0} ))
# Version d'essai : BUILD_NUMBER (numéro de construction GitHub) en 4e partie, « 1.0.2.7 » ;
# vraie version : « 1.0.2 ». Le code de version suit (base × 1000 + construction, 999 pour la vraie).
if [ -n "${BUILD_NUMBER:-}" ]; then
    VERSION_NAME="$VERSION_NAME.$BUILD_NUMBER"
    VERSION_CODE=$(( VERSION_BASE * 1000 + BUILD_NUMBER % 999 ))
else
    VERSION_CODE=$(( VERSION_BASE * 1000 + 999 ))
fi
OUTPUT_APK="${OUTPUT_APK:-$PROJECT_DIR/build/multiACE-Bridge-Android-$VERSION_NAME.apk}"
KEYSTORE="${KEYSTORE:-$PROJECT_DIR/bridge-mobile.keystore}"
KEYSTORE_PASS="${KEYSTORE_PASS:?Definir KEYSTORE_PASS dans l environnement}"
KEY_ALIAS="${KEY_ALIAS:-bridgemobile}"

SLICER_APK_URL="https://github.com/taylormadearmy/u1-slicer-for-android/releases/download/v5.0.15/u1-slicer-orca-v5.0.15.apk"
SLICER_SO_SHA256="ef51826082b6e46ea94fb368e25e874312b3dfc1804623f461b082fce096fd0e"

if [ -n "${ANDROID_HOME:-}" ] && [ -f "$ANDROID_HOME/platforms/android-35/android.jar" ] \
        && [ -x "$ANDROID_HOME/build-tools/35.0.0/aapt2" ]; then
    echo "Outils Android du système : $ANDROID_HOME"
else
    export JAVA_HOME="${JAVA_HOME:-$TOOLCHAIN_DIR/jdk}"
    ANDROID_HOME="$TOOLCHAIN_DIR/android-sdk"
    mkdir -p "$TOOLCHAIN_DIR/dl"
    if [ ! -x "$JAVA_HOME/bin/javac" ]; then
        echo "Téléchargement du JDK 17 (Temurin)…"
        curl -L --fail -o "$TOOLCHAIN_DIR/dl/jdk17.tar.gz" \
            'https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse'
        mkdir -p "$JAVA_HOME"
        tar xzf "$TOOLCHAIN_DIR/dl/jdk17.tar.gz" -C "$JAVA_HOME" --strip-components=1
    fi
    if [ ! -f "$ANDROID_HOME/platforms/android-35/android.jar" ]; then
        echo "Téléchargement de la plateforme Android 35…"
        curl -L --fail -o "$TOOLCHAIN_DIR/dl/platform35.zip" \
            'https://dl.google.com/android/repository/platform-35_r02.zip'
        mkdir -p "$ANDROID_HOME/platforms"
        unzip -q -o "$TOOLCHAIN_DIR/dl/platform35.zip" -d "$ANDROID_HOME/platforms"
    fi
    if [ ! -x "$ANDROID_HOME/build-tools/35.0.0/aapt2" ]; then
        echo "Téléchargement des build-tools 35.0.0…"
        curl -L --fail -o "$TOOLCHAIN_DIR/dl/buildtools35.zip" \
            'https://dl.google.com/android/repository/build-tools_r35_linux.zip'
        rm -rf "$TOOLCHAIN_DIR/bt-extract"
        mkdir -p "$TOOLCHAIN_DIR/bt-extract" "$ANDROID_HOME/build-tools"
        unzip -q -o "$TOOLCHAIN_DIR/dl/buildtools35.zip" -d "$TOOLCHAIN_DIR/bt-extract"
        rm -rf "$ANDROID_HOME/build-tools/35.0.0"
        mv "$TOOLCHAIN_DIR/bt-extract/android-15" "$ANDROID_HOME/build-tools/35.0.0"
        rm -rf "$TOOLCHAIN_DIR/bt-extract"
    fi
    export PATH="$JAVA_HOME/bin:$PATH"
fi
PLATFORM_JAR="$ANDROID_HOME/platforms/android-35/android.jar"
BUILD_TOOLS="$ANDROID_HOME/build-tools/35.0.0"

# Moteur de tranchage (binaire non modifié de Your One Slicer v5.0.15)
SO="$TOOLCHAIN_DIR/slicer/libprusaslicer-jni.so"
if [ ! -f "$SO" ] || [ "$(sha256sum "$SO" | cut -d' ' -f1)" != "$SLICER_SO_SHA256" ]; then
    echo "Téléchargement du moteur de tranchage (Your One Slicer v5.0.15)…"
    mkdir -p "$TOOLCHAIN_DIR/slicer"
    curl -L --fail -o "$TOOLCHAIN_DIR/slicer/slicer.apk" "$SLICER_APK_URL"
    unzip -q -o -j "$TOOLCHAIN_DIR/slicer/slicer.apk" 'lib/arm64-v8a/libprusaslicer-jni.so' -d "$TOOLCHAIN_DIR/slicer"
fi
if [ "$(sha256sum "$SO" | cut -d' ' -f1)" != "$SLICER_SO_SHA256" ]; then
    echo "Empreinte du moteur de tranchage inattendue : arrêt." >&2
    exit 1
fi

if [ ! -f "$KEYSTORE" ]; then
    echo "Clé de signature introuvable : $KEYSTORE" >&2
    exit 1
fi

BUILD_DIR="$PROJECT_DIR/build"
rm -rf "$BUILD_DIR/compiled" "$BUILD_DIR/gen" "$BUILD_DIR/classes" "$BUILD_DIR/dex" "$BUILD_DIR/native" \
    "$BUILD_DIR/tests" "$BUILD_DIR"/*.apk
mkdir -p "$BUILD_DIR/compiled" "$BUILD_DIR/gen" "$BUILD_DIR/classes" "$BUILD_DIR/dex" "$BUILD_DIR/tests"
mkdir -p "$(dirname "$OUTPUT_APK")"

echo "Compilation des ressources (version $VERSION_NAME, code $VERSION_CODE)…"
"$BUILD_TOOLS/aapt2" compile --dir "$PROJECT_DIR/res" -o "$BUILD_DIR/compiled/res.zip"
"$BUILD_TOOLS/aapt2" link \
    -I "$PLATFORM_JAR" \
    --manifest "$PROJECT_DIR/AndroidManifest.xml" \
    --java "$BUILD_DIR/gen" \
    --min-sdk-version 26 --target-sdk-version 35 \
    --version-code "$VERSION_CODE" --version-name "$VERSION_NAME" --replace-version \
    -A "$PROJECT_DIR/assets" \
    -o "$BUILD_DIR/unsigned.apk" \
    "$BUILD_DIR/compiled/res.zip"

echo "Compilation Java…"
find "$PROJECT_DIR/src" "$BUILD_DIR/gen" -name '*.java' > "$BUILD_DIR/sources.txt"
javac -encoding UTF-8 -source 8 -target 8 -nowarn \
    -bootclasspath "$PLATFORM_JAR" \
    -classpath "$PLATFORM_JAR" \
    -d "$BUILD_DIR/classes" \
    @"$BUILD_DIR/sources.txt"

echo "Tests hors ligne…"
javac -encoding UTF-8 -nowarn -classpath "$BUILD_DIR/classes:$PLATFORM_JAR" \
    -d "$BUILD_DIR/tests" "$PROJECT_DIR"/tests/*.java
failed=0
for t in "$PROJECT_DIR"/tests/*.java; do
    name="$(basename "$t" .java)"
    if java -cp "$BUILD_DIR/tests:$BUILD_DIR/classes:$PLATFORM_JAR" "fr.dragg.multiacebridge.$name" > "$BUILD_DIR/tests/$name.log" 2>&1; then
        echo "  OK     $name ($(tail -n 1 "$BUILD_DIR/tests/$name.log"))"
    else
        echo "  ÉCHEC  $name"
        sed 's/^/         /' "$BUILD_DIR/tests/$name.log" | tail -n 25
        failed=$((failed + 1))
    fi
done
if [ "$failed" -ne 0 ]; then
    echo "$failed test(s) en échec : pas d'APK." >&2
    exit 1
fi

echo "Conversion en DEX…"
# shellcheck disable=SC2046
"$BUILD_TOOLS/d8" --release --lib "$PLATFORM_JAR" \
    --output "$BUILD_DIR/dex" \
    $(find "$BUILD_DIR/classes" -name '*.class')
(cd "$BUILD_DIR/dex" && zip -q "$BUILD_DIR/unsigned.apk" classes.dex)

# Moteur de tranchage ajouté au chemin lib/arm64-v8a/ sans réécrire l'APK : resources.arsc doit rester
# stocké (non compressé) et aligné, sinon Android refuse l'installation (correctif 9.1 de U1 Home).
mkdir -p "$BUILD_DIR/native/lib/arm64-v8a"
cp "$SO" "$BUILD_DIR/native/lib/arm64-v8a/"
(cd "$BUILD_DIR/native" && zip -q -9 "$BUILD_DIR/unsigned.apk" lib/arm64-v8a/libprusaslicer-jni.so)

echo "Alignement et signature…"
"$BUILD_TOOLS/zipalign" -f -p 4 "$BUILD_DIR/unsigned.apk" "$BUILD_DIR/aligned.apk"
"$BUILD_TOOLS/apksigner" sign \
    --ks "$KEYSTORE" \
    --ks-key-alias "$KEY_ALIAS" \
    --ks-pass env:KEYSTORE_PASS \
    --key-pass env:KEYSTORE_PASS \
    --out "$OUTPUT_APK" \
    "$BUILD_DIR/aligned.apk"
rm -f "$BUILD_DIR/unsigned.apk" "$BUILD_DIR/aligned.apk"

echo "Vérification…"
"$BUILD_TOOLS/apksigner" verify --print-certs "$OUTPUT_APK" | grep -E "Signer #1 certificate (DN|SHA-256)"
"$BUILD_TOOLS/aapt2" dump badging "$OUTPUT_APK" | head -n 3
sha256sum "$OUTPUT_APK"
ls -lh "$OUTPUT_APK"
