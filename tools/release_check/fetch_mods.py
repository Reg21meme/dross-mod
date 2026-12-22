"""Downloads the newest NeoForge file (for the Minecraft version in gradle.properties) of each Modrinth project into a folder, checking its sha1.
Usage: fetch_mods.py <out dir> <slug>..."""
import hashlib
import json
import os
import sys
import urllib.request

UA = {"User-Agent": "dross-mod-compat-test"}
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
def _gradle_property(name):
    """A value from the project's gradle.properties (two folders up), so the tool follows the branch's versions."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "gradle.properties")
    for line in open(path, encoding="utf-8"):
        if line.strip().startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("gradle.properties has no " + name)


mc = _gradle_property("minecraft_version")
for slug in sys.argv[2:]:
    url = ("https://api.modrinth.com/v2/project/" + slug + "/version?loaders=%5B%22neoforge%22%5D&game_versions=%5B%22" + mc + "%22%5D")
    versions = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA)))
    v = versions[0]
    f = next((f for f in v["files"] if f.get("primary")), v["files"][0])
    data = urllib.request.urlopen(urllib.request.Request(f["url"], headers=UA)).read()
    sha1 = hashlib.sha1(data).hexdigest()
    if sha1 != f["hashes"]["sha1"]:
        raise SystemExit(slug + ": sha1 mismatch")
    name = os.path.basename(f["filename"])
    open(os.path.join(out, name), "wb").write(data)
    print(slug, v["version_number"], name, len(data), "bytes, sha1 ok")
