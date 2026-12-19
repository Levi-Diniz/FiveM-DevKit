"""Compare two .ycd.xml files by decoded values: python verify_crawl.py export/X.ycd.xml export/roundtrip/X.ycd.xml

CodeWalker writes names back as hash_XXXXXXXX, so animations are matched by their data. Exit code 1 on any mismatch.
"""
import math
import sys
import xml.etree.ElementTree as ET

TOLERANCE = 1e-5


def column(channel, frames):
    kind = channel.find("Type").get("value")
    if kind == "StaticFloat":
        return [float(channel.find("Value").get("value"))] * frames
    values = [float(x) for x in channel.find("Values").text.split()]
    if kind == "IndirectQuantizeFloat":
        return [values[int(i)] for i in channel.find("Frames").text.split()]
    return values


def decode(path):
    root = ET.parse(path).getroot()
    out = {}
    for anim in root.find("Animations"):
        name = anim.find("Hash").text
        bones = [(int(b.find("BoneId").get("value")), int(b.find("Track").get("value"))) for b in anim.find("BoneIds")]
        frames = int(anim.find("FrameCount").get("value"))
        items = list(anim.find("Sequences")[0].find("SequenceData"))
        data = {}
        for key, item in zip(bones, items):
            chans = list(item.find("Channels"))
            kinds = [c.find("Type").get("value") for c in chans]
            if kinds == ["StaticQuaternion"]:
                v = chans[0].find("Value")
                data[key] = [tuple(float(v.get(k)) for k in "xyzw")] * frames
            elif kinds == ["StaticVector3"]:
                v = chans[0].find("Value")
                data[key] = [tuple(float(v.get(k)) for k in "xyz")] * frames
            elif kinds[-1] == "CachedQuaternion1":
                index = int(chans[-1].find("QuatIndex").get("value"))
                cols = [column(c, frames) for c in chans[:3]]
                seq = []
                for f in range(frames):
                    comp = [c[f] for c in cols]
                    rest = math.sqrt(max(1 - sum(x * x for x in comp), 0.0))
                    comp.insert(index, rest)
                    seq.append(tuple(comp))
                data[key] = seq
            else:
                cols = [column(c, frames) for c in chans]
                data[key] = [tuple(c[f] for c in cols) for f in range(frames)]
        out[name] = (frames, data)
    return out


def diff(left, right):
    frames, data = left
    rframes, rdata = right
    if frames != rframes or set(data) != set(rdata):
        return None
    worst = 0.0
    for key, seq in data.items():
        for f in range(frames):
            p, q = seq[f], rdata[key][f]
            if len(p) == 4:
                d = min(math.dist(p, q), math.dist(p, tuple(-x for x in q)))
            else:
                d = math.dist(p, q)
            worst = max(worst, d)
    return worst


def main(a, b):
    left, right = decode(a), decode(b)
    failed = len(left) != len(right)
    for name, entry in left.items():
        options = [(diff(entry, other), other_name) for other_name, other in right.items()]
        options = [o for o in options if o[0] is not None]
        if not options:
            print(name, "NO MATCH: no animation with the same frames and bones")
            failed = True
            continue
        worst, match = min(options)
        failed = failed or worst > TOLERANCE
        print(name, entry[0], "frames", len(entry[1]), "tracks", "-> match", match, "max diff", round(worst, 6))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
