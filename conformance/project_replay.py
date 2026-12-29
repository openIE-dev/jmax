"""Check signed project replays separately from full acceptance decisions."""
import subprocess

ID = "continuity-rc5"
PIN = "49b81b5d290938822f3410256f9ad6502b797fd77f72c1fc02fcfae128d81dfb"


def check(base, load, digest):
    def require(ok, name):
        if not ok:
            raise ValueError("Project replay " + name)

    path = base / "evidence" / ID
    manifest = path / "manifest.json"
    require(digest(manifest) == PIN, "manifest")
    for name, checksum in load(manifest)["files"].items():
        require(digest(path / name) == checksum, name)
    key = path.parent / "notebook-rc2/allowed_signers"
    for document in (manifest, path / "SHA256SUMS"):
        p = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", key, "-I", "jmax-build",
                            "-n", "jmax-build", "-s", str(document)+".sig"],
                           input=document.read_bytes(), capture_output=True, timeout=10)
        require(p.returncode == 0, document.name)
    for host in ("mac", "linux"):
        folder = path / host
        perms = load(folder / "permissions.json")
        api = load(folder / "api.json")
        require(api["versions"]["0.1.34-rc.5"]["binary"] == perms["runtime"] ==
                load(path.parent / "qualification-rc5" / host / "results.json")["binary"], "engine")
        require(len(set(perms["tools"])) == perms["pings"] == 92 and perms["file_recovery"]
                and perms["denied_pairs"] == 92*91 and perms["withheld"] == 184, "permissions")
        for field, count, changes in (("commands", 99, ["mcp"]), ("schemas", 92, [])):
            item = api[field]
            require(item["before"] == item["after"] == count and not item["added"] and
                    not item["removed"] and list(item["changed"]) == changes, field)
        for release in ("0.1.33", "0.1.34-rc.5"):
            data = load(folder / (release+".json"))
            require(len(data["examples"]) == 7 and len(data["numerical"]) == 12 and
                    sum(not value["ok"] for value in data["numerical"].values()) == 3, "cases")
            require(data["examples"]["run examples/plotting/plot.jm"]["points"] == 9, "plot")
            guide = load(folder / "guides.json")[release]
            require(guide["solar_w"] == guide["restored_w"] == 304 and guide["sensitivity"] == 1, "guide")
