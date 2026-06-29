#!/usr/bin/env python3
"""
narrate — local text-to-speech for "all things narration", powered by Kokoro (voice: Heart).

Dependency-light: system python3 + ffmpeg only (PIL optional, for book covers).
Audio decode/concat/encode is all done through ffmpeg, so no soundfile/numpy needed.

Subcommands
-----------
  narrate say "some text"                 -> speak a string
  narrate file notes.md                   -> narrate a .txt/.md file
  narrate book ./book_dir                 -> build a chaptered .m4b audiobook
                                              (a folder of .md/.txt files, sorted,
                                               OR a manifest.json [{title,text|src,...}])

Common flags
------------
  -o, --out PATH        output file (.mp3 | .wav | .m4a | .m4b). Sensible default per mode.
  --voice NAME          Kokoro voice (default: af_heart = "Heart")
  --clean MODE          markdown cleaning: md (default) | plain | none
  --gap SECONDS         pause inserted between chunks (default 0.3)
  --play                play the result when done (macOS afplay)
  --server URL          override Kokoro endpoint (else auto-detect / $KOKORO_URL)

Book-only flags
---------------
  --title / --author / --narrator / --year / --subtitle
  --cover auto|none|PATH        auto = generate a cover (needs PIL); default auto

Env: KOKORO_URL overrides the endpoint. KOKORO_VOICE overrides the default voice.
"""
import argparse, json, os, re, subprocess, sys, tempfile, urllib.request, urllib.error, glob, shutil

SR = 24000
DEFAULT_VOICE = os.environ.get("KOKORO_VOICE", "af_heart")
CANDIDATE_SERVERS = [
    os.environ.get("KOKORO_URL"),
    "http://localhost:8081",
    "http://127.0.0.1:8081",
]
MAX_CHARS = 1500


# ----------------------------- server -----------------------------
def detect_server(override=None):
    cands = [override] + CANDIDATE_SERVERS if override else CANDIDATE_SERVERS
    for base in cands:
        if not base:
            continue
        base = base.rstrip("/")
        if base.endswith("/tts"):
            base = base[:-4]
        try:
            with urllib.request.urlopen(base + "/health", timeout=4) as r:
                info = json.loads(r.read())
                if info.get("status") == "ok":
                    return base, info
        except Exception:
            continue
    sys.exit("ERROR: no Kokoro server reachable. Start one with `python cli/kokoro/server.py` "
             "(see cli/kokoro/README.md), or set KOKORO_URL to your endpoint.")


def tts_bytes(base, text, voice, retries=4):
    body = json.dumps({"text": text, "voice": voice}).encode()
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(base + "/tts", data=body,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.read()
        except Exception as e:
            last = e
            sys.stderr.write(f"  ! tts retry {i+1}: {e}\n")
    raise RuntimeError(f"TTS failed: {last}")


# ----------------------------- text -----------------------------
ABBREV = [
    (r"\be\.g\.", "for example"), (r"\bi\.e\.", "that is"),
    (r"\betc\.", "and so on"), (r"\bvs\.?\b", "versus"),
    (r"\bapprox\.", "approximately"), (r"\bw/\b", "with"),
]

def expand_symbols(t):
    t = re.sub(r"(\d)\s*%", r"\1 percent", t)
    t = t.replace("%", " percent")
    t = re.sub(r"\$\s?(\d[\d,]*)\s?[kK]\b", lambda m: m.group(1).replace(",", "") + " thousand dollars", t)
    t = re.sub(r"\$\s?(\d[\d,]*)\b", lambda m: m.group(1).replace(",", "") + " dollars", t)
    t = re.sub(r"(\d)\s*[xX]\b", r"\1 times", t)
    t = t.replace(" & ", " and ")
    t = t.replace("→", " leads to ").replace("->", " leads to ")
    t = t.replace("24/7", "twenty-four seven")
    for pat, rep in ABBREV:
        t = re.sub(pat, rep, t, flags=re.I)
    return t


def clean_markdown(text, mode="md"):
    """mode: md (strip markdown -> spoken) | plain (just collapse ws) | none."""
    if mode == "none":
        return text.strip()
    t = text
    if mode == "md":
        t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)          # yaml frontmatter
        t = re.sub(r"```.*?```", " ", t, flags=re.S)                # code fences
        t = re.sub(r"`([^`]*)`", r"\1", t)                          # inline code
        t = re.sub(r"<[^>]+>", " ", t)                              # html
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)                 # images
        t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)              # links -> text
        t = re.sub(r"https?://\S+", " ", t)                         # bare urls
        # tables -> linearized rows
        def table_row(m):
            cells = [c.strip() for c in m.group(0).strip().strip("|").split("|")]
            cells = [c for c in cells if c and not re.fullmatch(r"[-: ]+", c)]
            return (". ".join(cells) + ". ") if cells else ""
        t = re.sub(r"^\|.*\|\s*$", table_row, t, flags=re.M)
        # headings -> spoken line with terminal period
        t = re.sub(r"^\s{0,3}#{1,6}\s*(.+?)\s*#*\s*$",
                   lambda m: m.group(1).rstrip(".") + ".", t, flags=re.M)
        # list markers -> sentence-ish lines
        t = re.sub(r"^\s*[-*+]\s+", "", t, flags=re.M)
        t = re.sub(r"^\s*\d+[.)]\s+", "", t, flags=re.M)
        t = re.sub(r"^\s*>\s?", "", t, flags=re.M)                  # blockquotes
        t = t.replace("**", "").replace("__", "")
        t = re.sub(r"(?<!\w)[*_]([^*_]+)[*_](?!\w)", r"\1", t)      # emphasis
        t = re.sub(r"^\s*([-*_=]){3,}\s*$", "", t, flags=re.M)      # rules
        t = expand_symbols(t)
    # collapse blank lines (paragraph breaks drive pauses)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def chunk_text(text, max_chars=MAX_CHARS):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, cur = [], ""
    def flush():
        nonlocal cur
        if cur.strip():
            chunks.append(cur.strip())
        cur = ""
    for p in paras:
        if len(p) <= max_chars:
            if len(cur) + len(p) + 1 <= max_chars:
                cur = (cur + "\n" + p) if cur else p
            else:
                flush(); cur = p
        else:
            flush()
            for s in re.split(r"(?<=[.!?])\s+", p):
                if len(s) > max_chars:
                    for i in range(0, len(s), max_chars):
                        chunks.append(s[i:i+max_chars].strip())
                    continue
                if len(cur) + len(s) + 1 <= max_chars:
                    cur = (cur + " " + s) if cur else s
                else:
                    flush(); cur = s
            flush()
    flush()
    return [c for c in chunks if c.strip()]


# ----------------------------- audio (ffmpeg) -----------------------------
def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-2000:] + "\n")
        raise RuntimeError("ffmpeg failed: " + " ".join(cmd[:6]) + " ...")
    return r


def synth_to_wav(base, text, out_wav, voice, gap=0.3, workdir=None, label=""):
    """Synthesize text into a single 24k mono pcm16 WAV via ffmpeg concat."""
    chunks = chunk_text(text)
    own_tmp = workdir is None
    workdir = workdir or tempfile.mkdtemp(prefix="narrate_")
    os.makedirs(workdir, exist_ok=True)
    try:
        sil = os.path.join(workdir, "_sil.wav")
        if gap > 0 and not os.path.exists(sil):
            _run(["ffmpeg", "-y", "-f", "lavfi", "-i",
                  f"anullsrc=r={SR}:cl=mono", "-t", f"{gap}",
                  "-c:a", "pcm_s16le", sil])
        parts = []
        for i, ch in enumerate(chunks):
            raw = tts_bytes(base, ch, voice)
            cw = os.path.join(workdir, f"c{i:04d}.wav")
            p = subprocess.run(["ffmpeg", "-y", "-i", "pipe:0", "-ar", str(SR),
                                "-ac", "1", "-c:a", "pcm_s16le", cw],
                               input=raw, capture_output=True)
            if p.returncode != 0:
                sys.stderr.write(p.stderr.decode()[-1500:] + "\n")
                raise RuntimeError("chunk encode failed")
            parts.append(cw)
            if gap > 0 and i < len(chunks) - 1:
                parts.append(sil)
            sys.stderr.write(f"\r  {label} chunk {i+1}/{len(chunks)}   ")
            sys.stderr.flush()
        sys.stderr.write("\n")
        lst = os.path.join(workdir, "concat.txt")
        with open(lst, "w") as f:
            for p in parts:
                f.write(f"file '{p}'\n")
        os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
        _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
              "-c:a", "pcm_s16le", out_wav])
        return out_wav
    finally:
        if own_tmp:
            shutil.rmtree(workdir, ignore_errors=True)


def wav_ms(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nokey=1:noprint_wrappers=1", path],
                       capture_output=True, text=True)
    return int(round(float(r.stdout.strip()) * 1000))


def encode(in_wav, out_path, bitrate="96k"):
    ext = os.path.splitext(out_path)[1].lower()
    if ext == ".wav":
        shutil.copy(in_wav, out_path); return
    codec = "libmp3lame" if ext == ".mp3" else "aac"
    _run(["ffmpeg", "-y", "-i", in_wav, "-c:a", codec, "-b:a", bitrate,
          "-movflags", "+faststart", out_path])


def play(path):
    if shutil.which("afplay"):
        subprocess.run(["afplay", path])


# ----------------------------- cover -----------------------------
def make_cover(out_png, title, subtitle="", author="", narrator="Heart · Kokoro TTS"):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        sys.stderr.write("  (PIL not available; skipping cover)\n"); return None
    W = H = 1600
    img = Image.new("RGB", (W, H), (16, 18, 22)); d = ImageDraw.Draw(img)
    GOLD, FG, SUB = (212, 175, 55), (236, 238, 242), (150, 156, 166)
    GEO = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
    GEOI = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
    HELV = "/System/Library/Fonts/Helvetica.ttc"
    def fnt(p, s):
        try: return ImageFont.truetype(p, s)
        except Exception: return ImageFont.load_default()
    m = 70
    d.rectangle([m, m, W-m, H-m], outline=(40, 44, 52), width=3)
    d.rectangle([m+14, m+14, W-m-14, H-m-14], outline=GOLD, width=2)
    def center(txt, y, f, fill, maxw=W-2*(m+70)):
        words, lines, cur = txt.split(), [], ""
        for w in words:
            if d.textlength((cur+" "+w).strip(), font=f) <= maxw: cur = (cur+" "+w).strip()
            else: lines.append(cur); cur = w
        if cur: lines.append(cur)
        lh = (f.getbbox("Ag")[3]-f.getbbox("Ag")[1]) + 22
        for ln in lines:
            d.text(((W-d.textlength(ln, font=f))/2, y), ln, font=f, fill=fill); y += lh
        return y
    y = center(title, 470, fnt(GEO, 130), FG)
    d.line([(W/2-120, y+40), (W/2+120, y+40)], fill=GOLD, width=3)
    if subtitle: center(subtitle, y+90, fnt(GEOI, 50), SUB)
    if author: center(author, H-470, fnt(HELV, 46), FG)
    if narrator: center("Narrated by " + narrator, H-380, fnt(HELV, 38), SUB)
    img.save(out_png, "PNG"); return out_png


# ----------------------------- m4b -----------------------------
def build_m4b(chapter_wavs, titles, out, meta, cover=None, bitrate="96k"):
    workdir = tempfile.mkdtemp(prefix="narrate_m4b_")
    try:
        lst = os.path.join(workdir, "concat.txt")
        with open(lst, "w") as f:
            for w in chapter_wavs:
                f.write(f"file '{os.path.abspath(w)}'\n")
        ff = os.path.join(workdir, "ffmeta.txt")
        lines = [";FFMETADATA1",
                 f"title={meta.get('title','')}", f"album={meta.get('title','')}",
                 f"artist={meta.get('author','')}", f"album_artist={meta.get('narrator','')}",
                 f"composer={meta.get('narrator','')}", "genre=Audiobook",
                 f"date={meta.get('year','')}", f"comment={meta.get('subtitle','')}",
                 "media_type=2"]
        start = 0
        for w, t in zip(chapter_wavs, titles):
            end = start + wav_ms(w)
            tt = re.sub(r"[\\=;#\n]", " ", t)
            lines += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={start}", f"END={end}", f"title={tt}"]
            start = end
        open(ff, "w").write("\n".join(lines) + "\n")
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", ff]
        if cover and os.path.exists(cover):
            cmd += ["-i", cover]
        cmd += ["-map_metadata", "1", "-map", "0:a"]
        if cover and os.path.exists(cover):
            cmd += ["-map", "2:v", "-c:v", "mjpeg", "-disposition:v:0", "attached_pic"]
        cmd += ["-c:a", "aac", "-b:a", bitrate, "-ar", str(SR), "-movflags", "+faststart", out]
        _run(cmd)
        return start  # total ms
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


# ----------------------------- commands -----------------------------
def cmd_say(a):
    base, info = detect_server(a.server)
    out = a.out or "narration.mp3"
    wav = out if out.lower().endswith(".wav") else out + ".tmp.wav"
    synth_to_wav(base, a.text, wav, a.voice, a.gap, label="say")
    if wav != out:
        encode(wav, out); os.remove(wav)
    print("✓", out)
    if a.play: play(out)


def cmd_file(a):
    base, info = detect_server(a.server)
    text = clean_markdown(open(a.input).read(), a.clean)
    out = a.out or (os.path.splitext(os.path.basename(a.input))[0] + ".mp3")
    wav = out if out.lower().endswith(".wav") else out + ".tmp.wav"
    synth_to_wav(base, text, wav, a.voice, a.gap, label=os.path.basename(a.input))
    if wav != out:
        encode(wav, out); os.remove(wav)
    print("✓", out)
    if a.play: play(out)


def _gather_book(src):
    """Return list of {title, text} from a manifest.json or a dir of .md/.txt."""
    if os.path.isfile(src) and src.endswith(".json"):
        man = json.load(open(src))
        items = []
        for e in man:
            txt = e.get("text_inline")
            if not txt:
                p = e.get("text") or e.get("src")
                txt = open(p).read()
            items.append({"title": e.get("title", "Chapter"), "raw": txt,
                          "src_is_text": bool(e.get("text"))})
        return items
    files = sorted(glob.glob(os.path.join(src, "**", "*.md"), recursive=True) +
                   glob.glob(os.path.join(src, "**", "*.txt"), recursive=True))
    items = []
    for p in files:
        raw = open(p).read()
        h1 = next((l[2:].strip() for l in raw.splitlines() if l.startswith("# ")), None)
        items.append({"title": h1 or os.path.splitext(os.path.basename(p))[0], "raw": raw,
                      "src_is_text": p.endswith(".txt")})
    return items


def cmd_book(a):
    base, info = detect_server(a.server)
    items = _gather_book(a.input)
    if not items:
        sys.exit("No .md/.txt files (or manifest) found in: " + a.input)
    title = a.title or "Audiobook"
    out = a.out or (re.sub(r"[^\w]+", "-", title).strip("-") + ".m4b")
    build = os.path.join(os.path.dirname(os.path.abspath(out)) or ".", ".narrate_build")
    os.makedirs(build, exist_ok=True)
    chapter_wavs, titles = [], []
    for i, it in enumerate(items):
        cw = os.path.join(build, f"ch{i:03d}.wav")
        titles.append(it["title"])
        chapter_wavs.append(cw)
        if os.path.exists(cw) and os.path.getsize(cw) > 1000:
            print(f"= ch{i:03d} exists, skip ({it['title'][:50]})"); continue
        mode = a.clean if not it["src_is_text"] else "plain"
        text = clean_markdown(it["raw"], mode)
        print(f"+ ch{i:03d} {it['title'][:55]} ({len(text)} chars)")
        synth_to_wav(base, text, cw, a.voice, a.gap, workdir=os.path.join(build, f"w{i:03d}"),
                     label=f"ch{i:03d}")
    cover = None
    if a.cover != "none":
        cover = a.cover if a.cover not in ("auto",) else os.path.join(build, "cover.png")
        if a.cover == "auto":
            make_cover(cover, title, a.subtitle or "", a.author or "", a.narrator)
    meta = {"title": title, "subtitle": a.subtitle or "", "author": a.author or "",
            "narrator": a.narrator, "year": a.year or ""}
    total = build_m4b(chapter_wavs, titles, out, meta, cover, a.bitrate)
    print(f"✓ {out}  ({len(chapter_wavs)} chapters, {total/3600000:.2f} h, {os.path.getsize(out)/1e6:.1f} MB)")
    if a.play: play(out)


def main():
    ap = argparse.ArgumentParser(prog="narrate", description="Local TTS narration via Kokoro (Heart).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("-o", "--out")
        p.add_argument("--voice", default=DEFAULT_VOICE)
        p.add_argument("--gap", type=float, default=0.3)
        p.add_argument("--play", action="store_true")
        p.add_argument("--server")

    s = sub.add_parser("say", help="speak a string"); s.add_argument("text"); common(s); s.set_defaults(fn=cmd_say)
    f = sub.add_parser("file", help="narrate a .txt/.md file"); f.add_argument("input")
    f.add_argument("--clean", default="md", choices=["md", "plain", "none"]); common(f); f.set_defaults(fn=cmd_file)
    b = sub.add_parser("book", help="build a chaptered .m4b audiobook"); b.add_argument("input")
    b.add_argument("--clean", default="md", choices=["md", "plain", "none"])
    b.add_argument("--title"); b.add_argument("--subtitle"); b.add_argument("--author")
    b.add_argument("--narrator", default="Heart · Kokoro TTS"); b.add_argument("--year")
    b.add_argument("--cover", default="auto"); b.add_argument("--bitrate", default="96k")
    common(b); b.set_defaults(fn=cmd_book)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
