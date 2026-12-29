"""Packaged plugin client. Replay human-readable chat reviews without a model/API in CI."""

import sys, json, hashlib, base64, zipfile, math
from pathlib import Path
from playwright.sync_api import expect
from assembly_check import invoke, setup, asset, files, OUT
import creative_briefs as briefs


def audit(s, r, key, stage):
    m = r["structuredContent"]
    assert m.get("saved") and m["passed"], str(m)[:410]
    b = m["mechanism"]
    a = b["artwork"]
    info = a["studio"]
    cards = a["concepts"]
    print(key, stage, info["state"], [(c["name"], c["deviation"]) for c in cards], flush=True)
    assert len(info["studies"]) == 9 and len(set(info["selected"])) == len(cards) == 3
    assert len(info["history"]) == info["round"] == stage - 1
    assert info["provisional"] == (stage < 3)
    assert max(info["similarities"]) <= info["threshold"] + 0.00001
    assert len(set(c["image"] for c in cards)) == 3
    read = s.call("assembly", action="review", project=m["project"], base=m["revision"])
    assert read["structuredContent"]["artwork"] == a
    for res in (r, read):
        assert [
            hashlib.sha256(base64.b64decode(c["data"])).hexdigest()
            for c in res["content"]
            if c["type"] == "image"
        ] == [info["sheet"]] + [c["image"] for c in cards]
    files(s, m)
    path = OUT / f"Review-{key}-R{stage}.zip"
    path.write_bytes(b"".join(asset(s, k) for k in b["archive"]))
    with zipfile.ZipFile(path) as z:
        assert json.loads(z.read("Design.json")) == json.loads(b["spec"]["art"])
        assert json.loads(z.read("Report.json"))["artwork"] == a
        assert z.read("Studies.png") == asset(s, info["sheet"])
        for c in cards:
            assert z.read(f"concept{c['index']}.png") == asset(s, c["image"])
    if key == "Coast":
        e = b["evaluation"]
        assert len(b["components"]) == 24 and len(b["connections"]) == 6 and len(b["pairs"]) == 276
        assert all(c["axialTest"] and c["style"] == "snap" for c in b["connections"])
        assert (
            e["coupledPoses"] == 1080
            and e["independentRoll"] == 864
            and e["insertionPairSamples"] > 0
        )
        assert e["maxLoopError"] < 1e-6 and [c["usable"] for c in e["controls"][:4]] == [
            [-22, 22],
            [-80, 0],
            [0, 80],
            [0, 48],
        ]
    elif key == "Iris":
        i = b["iris"]
        assert (
            i["closedMM2"] < 0.01
            and i["openMM2"] >= math.pi * 14**2 - 0.1
            and len(i["samples"]) == 121
        )
        assert b["joints"][-1]["samples"] == 145 and b["collisionTests"] > 0 and b["fabrication"]
    elif key == "Lamp":
        assert len(b["components"]) == 3 and sum(x["rays"] for x in b["occlusion"]) == 288
        assert any(0 < x["intercepted"] < 72 for x in b["occlusion"])
    elif key == "Driver":
        t = b["coupling"]
        assert t["blocked"] and t["poses"] == 97 and 0 < t["shaftMPa"] < 8 and 0 < t["shearMPa"] < 8
        frames = b["motions"]["Slider"]["frames"]
        assert frames[-1][2] == 0 and max(f[2] for f in frames) > 1
    elif key == "Clock":
        assert (
            b["coupling"]["poses"] == 1441
            and b["motions"]["Long"]["degrees"] == 4320
            and b["motions"]["Short"]["degrees"] == 360
        )
    else:
        raise AssertionError(key)
    return m


def product():
    return sys.argv[sys.argv.index("--creative") + 1]


def start(s):
    setup(s)
    key = product()
    q = briefs.coast(s) if key == "Coast" else getattr(briefs, key.lower())()
    reviews = json.loads(
        Path(__file__).with_name("fixtures").joinpath("review-" + key.lower() + ".json").read_text()
    )
    r = invoke(s, action="correct", **q)
    m = audit(s, r, key, 1)
    if key == "Lamp":
        bad = json.loads(q["art"])
        bad["concepts"] = [dict(bad["concepts"][0], name=str(i)) for i in range(3)]
        reject = invoke(s, action="test", kind="form", art=json.dumps(bad))["structuredContent"]
        assert not reject["passed"] and "distinct" in reject["reason"], reject
    old = m["mechanism"]["artwork"]["concepts"]
    assert reviews[0].pop("compared") == [c["name"] for c in old]
    for i, review in enumerate(reviews, 2):
        a = m["mechanism"]["artwork"]
        review["images"] = [c["image"] for c in a["concepts"]]

        def submit(data):
            return invoke(
                s,
                action="correct",
                project=m["project"],
                base=m["revision"],
                appraisal=json.dumps(data),
            )

        if key == "Lamp" and i == 2:
            for change in (
                dict(images=[]),
                dict(pairs=[]),
                dict(parameters={"height": -1}),
                dict(parameters={"height": 144}),
            ):
                invalid = submit(dict(review, **change))["structuredContent"]
                assert not invalid["passed"] and not invalid.get("saved"), str(invalid)[:300]
        r = submit(review)
        updated = audit(s, r, key, i)
        assert m["asset"] != updated["asset"] and updated["revision"] == m["revision"] + 1
        after = updated["mechanism"]["artwork"]
        assert (
            after["studio"]["history"][-1]["before"] == a["concepts"][after["chosen"] - 1]["image"]
        )
        assert after["concepts"][after["chosen"] - 1]["image"] not in review["images"]
        m = updated
    assert after["studio"]["state"] == "Reviewed" and len(after["studio"]["pairs"]) == 3
    print(
        "PASS baseline rank vs reviewed",
        min(old, key=lambda c: c["deviation"])["name"],
        after["concepts"][after["chosen"] - 1]["name"],
        flush=True,
    )
    return r


def exercise(page, ui, initial, server, saved):
    key = product()
    page.set_default_timeout(120000)
    expect.set_options(timeout=60000)
    page.set_viewport_size({"width": 1460, "height": 990})
    loc = lambda selector: ui.locator("#studioHost " + selector)
    act = lambda key: loc('[data-act="' + key + '"]').first.click()

    def snap(suffix):
        page.wait_for_timeout(650)
        loc(".page").screenshot(path=OUT / f"Review-{key}{suffix}.png")

    expect(loc("h1")).to_have_text(initial["structuredContent"]["title"])
    expect(loc(".reviewBadge")).to_contain_text("Reviewed")
    snap("")
    for action, suffix, count in [
        ("compareArt", "-compare", 3),
        ("historyArt", "-history", 3),
        ("studiesArt", "-studies", 1),
    ]:
        act(action)
        imgs = loc("dialog img")
        expect(imgs).to_have_count(count)
        assert imgs.evaluate_all(
            "async els=>{await Promise.all(els.map(e=>e.decode()));return els.every(e=>e.naturalWidth>600)}"
        )
        snap(suffix)
        act("close")
    print("PASS Studio", key, flush=True)
