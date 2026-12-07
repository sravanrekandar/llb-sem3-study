"""Package the current Sem3 study site and its published audio into a signed, offline Android app."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TOOLS_HOME = Path.home() / ".local/share/sem3-android"
DEFAULT_OUTPUT = ROOT / "build/android/Sem3-Study.apk"


def command(*args, **kwargs):
    subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def toolchain():
    sdk_roots = [Path(p) for p in [os.getenv("ANDROID_HOME"), os.getenv("ANDROID_SDK_ROOT")] if p]
    sdk_roots += [Path.home() / "Library/Android/sdk", Path.home() / "Android/Sdk", TOOLS_HOME / "sdk"]
    for sdk in sdk_roots:
        jar = sdk / "platforms/android-35/android.jar"
        tools = sdk / "build-tools/35.0.0"
        if jar.is_file() and tools.is_dir():
            break
    else:
        raise SystemExit("Install Android SDK Platform 35 and Build Tools 35.0.0, then set ANDROID_HOME.")
    java = Path(os.environ.get("JAVA_HOME", TOOLS_HOME / "jdk")) / "bin"
    if java.is_dir():
        os.environ["JAVA_HOME"] = str(java.parent)
        os.environ["PATH"] = str(java) + os.pathsep + os.environ["PATH"]
    if not shutil.which("javac") or not shutil.which("keytool"):
        raise SystemExit("Set JAVA_HOME to a JDK 17 or newer.")
    return jar, tools


def package_site(apk):
    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    assets = {Path("index.html")}
    assets.update(p.relative_to(ROOT) for p in (ROOT / "assets").rglob("*")
                  if p.is_file() and not p.name.startswith(".")
                  and not p.is_relative_to(ROOT / "assets/audio"))
    for paper in catalog["subjects"]:
        sid = paper["id"]
        assets.update([Path(paper["file"]), Path(paper.get("answersFile", f"data/answers/{sid}.json"))])
        recordings = set()
        keys = set()
        for field in ("audioFile", "fullAudioFile"):
            if field not in paper:
                continue
            path = Path(paper[field])
            if not (ROOT / path).is_file():
                # A later build will pick up this manifest once the generator publishes it.
                del paper[field]
                continue
            snapshot = (ROOT / path).read_bytes()
            bank = json.loads(snapshot)
            keys.update(bank)
            apk.writestr("assets/" + path.as_posix(), snapshot, zipfile.ZIP_DEFLATED)
            if field == "fullAudioFile":
                recordings.update(Path(part["src"]) for entry in bank.values() for part in entry["parts"])
                pack = f"{sid}-full-scripts.zip"
            else:
                for key, clip in bank.items():
                    recordings.add(Path("assets/audio") / sid / (key + ".mp3"))
                    if clip.get("fullEssay"):
                        recordings.add(Path("assets/audio") / sid / ("full-" + key + ".mp3"))
                pack = f"{sid}-scripts.zip"
            assets.add(path.parent / pack)
        for path in recordings:
            if not (ROOT / path).resolve().is_relative_to(ROOT / "assets/audio" / sid):
                raise ValueError(f"Unexpected recording path for {sid}: {path}")
        assets.update(recordings)
        paper["bundledAudioQuestions"] = len(keys)
        print(f'{paper["title"]}: {len(recordings)} MP3s for {len(keys)} questions', flush=True)
    apk.writestr("assets/data/catalog.json", json.dumps(catalog, ensure_ascii=False), zipfile.ZIP_DEFLATED)
    for path in sorted(assets):
        source = ROOT / path
        if not source.is_file() or not source.stat().st_size:
            raise ValueError(f"Missing or empty published asset: {path}")
        compression = zipfile.ZIP_STORED if path.suffix in (".mp3", ".zip") else zipfile.ZIP_DEFLATED
        apk.write(source, "assets/" + path.as_posix(), compression)


def signing_key():
    # A stable private key lets Android update the app in place on the next build.
    directory = TOOLS_HOME / "signing"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = directory / "sem3-study.p12"
    if not key.exists():
        with tempfile.TemporaryDirectory(dir=directory) as private:
            new_key = Path(private) / key.name
            command("keytool", "-genkeypair", "-storetype", "PKCS12", "-keystore", new_key,
                    "-alias", "sem3-study", "-storepass", "android", "-keypass", "android",
                    "-keyalg", "RSA", "-keysize", "3072", "-validity", "10000", "-dname", "CN=Sem3 Study")
            new_key.chmod(0o600)
            try:
                os.link(new_key, key)
            except FileExistsError:
                pass
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    jar, tools = toolchain()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Keep the previous working APK until the new package passes signature verification.
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        tmp = Path(work)
        classes = tmp / "classes"
        classes.mkdir()
        command(tools / "aapt2", "compile", "--dir", ROOT / "android/res", "-o", tmp / "res.zip")
        command(tools / "aapt2", "link", "-I", jar, "--manifest", ROOT / "android/AndroidManifest.xml",
                "--version-code", int(time.time()), "--version-name", datetime.now(timezone.utc).strftime("%Y.%m.%d"),
                "-o", tmp / "unsigned.apk", tmp / "res.zip")
        command("javac", "-encoding", "UTF-8", "-source", "8", "-target", "8", "-bootclasspath",
                os.pathsep.join(map(str, [jar, tools / "core-lambda-stubs.jar"])),
                "-d", classes, ROOT / "android/StudyActivity.java")
        command(tools / "d8", "--min-api", "26", "--lib", jar, "--output", tmp, *classes.rglob("*.class"))
        with zipfile.ZipFile(tmp / "unsigned.apk", "a") as apk:
            apk.write(tmp / "classes.dex", "classes.dex", zipfile.ZIP_DEFLATED)
            package_site(apk)
        command(tools / "zipalign", "-f", "4", tmp / "unsigned.apk", tmp / "aligned.apk")
        key = signing_key()
        signed = tmp / "Sem3-Study.apk"
        command(tools / "apksigner", "sign", "--ks", key, "--ks-key-alias", "sem3-study",
                "--ks-pass", "pass:android", "--v4-signing-enabled", "false",
                "--out", signed, tmp / "aligned.apk")
        command(tools / "apksigner", "verify", signed)
        signed.replace(output)
    print(f"Verified APK: {output} ({output.stat().st_size / 1_000_000:.1f} MB)")


if __name__ == "__main__":
    main()
