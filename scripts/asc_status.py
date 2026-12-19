#!/usr/bin/env python3
"""App Store の審査の状態を読むだけ（何も書き換えない）。

出すもの：各バージョンの状態、審査への提出の一覧（状態・出した日時・中の項目）。
Apple からのメッセージ本文（Resolution Center）は、この API では読めない。
使い方: python3 -I scripts/asc_status.py   （鍵は asc_appstore.py と同じ環境変数）
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asc_appstore as asc  # noqa: E402


def main():
    listing = json.loads((Path(__file__).resolve().parent.parent / "docs/appstore/listing.json").read_text(encoding="utf-8"))
    bundle_id = listing["app"]["bundleId"]
    api = asc.Api()
    found = api.get_ok("/v1/apps", params={"filter[bundleId]": bundle_id}, what="the app by bundle id")
    apps = [a for a in found.get("data") or [] if a["attributes"].get("bundleId") == bundle_id]
    if len(apps) != 1:
        raise asc.Fatal(f"{len(apps)} app records with bundle id {bundle_id} (expected 1)")
    app_id = apps[0]["id"]
    print(f"App {apps[0]['attributes'].get('name')} ({app_id})")

    print("\n== App Store versions")
    versions, _ = api.get_all(f"/v1/apps/{app_id}/appStoreVersions",
                              {"filter[platform]": "IOS", "limit": "200"}, "App Store versions")
    for v in versions:
        a = v["attributes"]
        print(f"  {a.get('versionString')}  state={asc.vstate(v)}  created={a.get('createdDate')}")

    print("\n== Review submissions (newest first)")
    subs, _ = api.get_all("/v1/reviewSubmissions",
                          {"filter[app]": app_id, "filter[platform]": "IOS", "limit": "50"}, "review submissions")
    subs.sort(key=lambda s: s["attributes"].get("submittedDate") or "", reverse=True)
    if not subs:
        print("  (none)")
    for s in subs:
        a = s["attributes"]
        print(f"  {s['id']}  state={a.get('state')}  submitted={a.get('submittedDate')}")
        items, _ = api.get_all(f"/v1/reviewSubmissions/{s['id']}/items", {"limit": "50"}, "review submission items")
        for it in items:
            print(f"      item state={it['attributes'].get('state')}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except asc.Fatal as e:
        print(f"::error::{e}")
        sys.exit(1)
