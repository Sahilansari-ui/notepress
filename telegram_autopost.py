import io
import json
import os
import sys
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_URL = "https://sahilansari-ui.github.io/notepress"
RESIZER_URL = "https://sahilansari-ui.github.io/sarkariphotoresizer/"
BRAND_NAME = "Reb ToolBox"
START_DATE = date(2026, 11, 30)

# 30 Topics x 9 Hooks = 270 Unique Posts (90 Days Zero-Repeat at 3/day)
TOPICS = [
    ("pw-black-pdf-to-white-printable", "PW Class Notes", "PW NOTES", "470 slides -> 50 readable pages", "Rs.900 -> Rs.90"),
    ("allen-digital-board-notes-printable", "Allen Digital Board Notes", "ALLEN NOTES", "Zero black boxes on white cards", "Save 80% Print Bill"),
    ("unacademy-dark-slides-to-white-pdf", "Unacademy Dark Slides", "UNACADEMY PDF", "Dark maroon & black -> pure white", "Bold Jet-Black Ink"),
    ("neet-2027-physics-oneshot-printable", "NEET 2027 Physics One-Shot", "NEET PHYSICS", "Derivations & graphs stay big", "500 -> 55 A4 Pages"),
    ("neet-biology-class-slides-printable", "NEET Biology NCERT Slides", "NEET BIOLOGY", "NCERT diagram boxes stay clean", "Zero Black Patch"),
    ("neet-chemistry-notes-black-to-white", "NEET Chemistry Reactions", "NEET CHEMISTRY", "Highlighter-safe bold black ink", "Crystal Clear Formulas"),
    ("jee-mains-physics-notes-printable", "JEE Mains Physics Notes", "JEE PHYSICS", "Anti-tiny handwriting auto width", "Pen-Friendly Layout"),
    ("jee-advanced-maths-board-notes", "JEE Advanced Maths Notes", "JEE MATHS", "Squish blank gaps, keep equations big", "Zero Watermark Free"),
    ("jee-chemistry-slides-to-white-book", "JEE Chemistry Dark Slides", "JEE CHEMISTRY", "Organic flowcharts in pure white", "Print Under Rs.80"),
    ("ssc-cgl-maths-dark-notes-printable", "SSC CGL Maths Board PDF", "SSC CGL PREP", "Compact white A4 revision book", "Save Rs.700+ Today"),
    ("ssc-chsl-gd-coaching-pdf-converter", "SSC CHSL & GD Coaching PDF", "SSC EXAMS", "Runs 100% free inside phone Chrome", "Zero Login Needed"),
    ("upsc-coaching-slides-printable-pdf", "UPSC Coaching Dark PPTs", "UPSC CSE", "Add lined Cornell side pen-margin", "Write Your Own Notes"),
    ("gate-engineering-notes-black-to-white", "GATE Circuit & Board Notes", "GATE EXAM", "Razor-sharp B&W circuit diagrams", "100% Browser Private"),
    ("class-12-cbse-board-notes-printable", "Class 12 CBSE One-Shot PDF", "CLASS 12 BOARDS", "100% real A4 print size preview", "Zero Money Waste"),
    ("class-11-science-notes-invert-pdf", "Class 11 Science Board PDF", "CLASS 11 NOTES", "Smart white-card protection engine", "No Black Boxes"),
    ("invert-pdf-without-black-box", "Black PDF Without Black Box", "STUDY HACK", "Fix normal PDF inverter mistakes", "1-Click Clean White"),
    ("reduce-500-page-pdf-to-50-pages", "500-Page PDF into 50 Pages", "MONEY SAVER", "Cut giant coaching PDFs by 80%", "Rs.900 -> Rs.90"),
    ("remove-blank-space-inside-pdf-slides", "Remove Slide Blank Space", "GAP SQUISHER", "Auto-remove empty slide strips", "2x Bigger Letters"),
    ("make-handwriting-dark-bold-pdf-print", "Dark Bold Stylus Print Ink", "INK BOLDENER", "Thin yellow/cyan -> solid black", "Highlighter Safe"),
    ("add-cornell-margin-to-pdf-notes", "Add Cornell Pen Margin", "CORNELL NOTES", "Extra ruled side space on every A4", "Smart Revision Book"),
    ("skip-duplicate-pyq-slides-in-pdf", "Skip Repeated PYQ Slides", "DUPLICATE CLEANER", "Auto-skip blank & repeated slides", "Zero Wasted Paper"),
    ("maroon-blue-slides-to-white-pdf", "Maroon & Blue Board Slides", "BOARD CLEANER", "No grey toner patches on paper", "Pure White Output"),
    ("smart-book-vs-6-in-1-pdf-layout", "Better Than 6-in-1 PDF Grid", "SMART LAYOUT", "Wide boards get full A4 width", "No Ant-Size Text"),
    ("free-alternative-digital-to-printable", "Free Digital-to-Printable", "WEB TOOL", "No app install • 100% free online", "Instant Download"),
    ("railway-rrb-ntpc-notes-printable", "Railway RRB NTPC Notes", "RAILWAY RRB", "Convert 400+ slides in 60 seconds", "Save 80% Cash"),
    ("banking-ibps-sbi-notes-pdf-converter", "Banking IBPS & SBI Notes", "BANKING EXAMS", "Clean DI graphs & tables in white", "Offline Privacy"),
    ("ca-foundation-inter-slides-printable", "CA Foundation & Inter PDF", "CA EXAMS", "Long lecture PDFs -> thin booklet", "Print Cost -80%"),
    ("cuet-ug-coaching-notes-black-to-white", "CUET UG 2027 Dark Notes", "CUET UG", "Instant live preview before print", "Free For Students"),
    ("nda-cds-defence-notes-printable-pdf", "NDA & CDS Defence Notes", "NDA / CDS", "Bold ink for maths & GAT slides", "Zero Ink Waste"),
    ("state-pcs-police-exam-notes-printable", "State PCS & Police Notes", "STATE EXAMS", "Whole chapter prints under Rs.80", "Crystal Clear Text"),
]

HOOKS = [
    ("Stop Paying Rs.900 to Print {topic}", "Print {topic} in crisp white for Rs.90 instead of Rs.900!"),
    ("How Toppers Print {topic} at 80% Less Cost", "Toppers never print raw dark slides — convert {topic} into a clean A4 book!"),
    ("Fix Black Boxes When Printing {topic}", "Normal PDF inverters ruin white question cards — fix {topic} in 1 click!"),
    ("Convert {topic} Into a Clean Study Book", "Turn 400+ dark slides of {topic} into a sharp pen-friendly study booklet."),
    ("Make {topic} Handwriting Dark & Bold", "Thin yellow & pink stylus notes become solid jet-black ink for {topic}!"),
    ("Phone Se {topic} Ko White Book Banao", "No laptop or app needed — convert {topic} right inside phone Chrome!"),
    ("Save 80% Printout Money on {topic}", "Before going to the photocopy shop, shrink {topic} pages without tiny text."),
    ("Print {topic} With Side Pen-Margin", "Add clean Cornell revision margins automatically while printing {topic}."),
    ("60-Second Smart Print Trick for {topic}", "Auto-skip blank slides & squish empty space inside {topic} completely free."),
]

AI_SCENES = [
    "confident young Indian female college student smiling warmly at a sunlit modern study desk holding crisp white printed study notes, coffee cup, laptop, aesthetic warm photography, vertical portrait, ultra realistic 4k",
    "stylish young Indian woman in smart casual kurti organizing neat white printed A4 study sheets in a bright aesthetic home office with indoor plants and warm window light, photorealistic editorial shot",
    "modern minimalist desk flatlay with clean white printed revision notebook, yellow highlighter pen, sleek laptop, warm morning sunlight shadows, aesthetic studygram photography",
    "young Indian female aspirant studying peacefully in a sunlit library with neat spiral bound white printed notes and highlighter, bokeh background, realistic lifestyle photography",
    "smart young Indian professional woman at a cozy cafe table with laptop and crisp white printed study sheets smiling subtly, natural daylight, cinematic lifestyle photo",
    "aesthetic bright study room setup with clean white printed exam notes, black pen, coffee mug, tablet showing dark lecture slide next to white paper printout, crisp realistic photo",
    "stylish Indian female student wearing glasses looking at neat white printed formula sheets at a clean wooden desk, soft golden hour sunlight, high quality editorial portrait",
    "clean modern corporate desk setup with crisp white printed presentation handouts, pen, laptop and coffee, bright airy workspace photography, vertical composition",
]

TG_OPENERS = [
    "🔥 <b>Printout Bill 80% Kam Karo!</b>",
    "⚡ <b>Smart Student Print Hack!</b>",
    "📚 <b>Toppers Ka Secret Notes Tool!</b>",
    "💡 <b>Photocopy Dukaan Jaane Se Pehle Ye Karo!</b>",
    "✅ <b>Zero Black Box • Pure White Print!</b>",
    "🚀 <b>60 Second Mein Compact Revision Book!</b>",
]

THEMES = [
    ("#0f172a", "#4f46e5", "#a5b4fc", "#1e1b4b"),
    ("#064e3b", "#10b981", "#6ee7b7", "#022c22"),
    ("#1e1b4b", "#ec4899", "#f9a8d4", "#500724"),
    ("#0c4a6e", "#0ea5e9", "#7dd3fc", "#082f49"),
    ("#451a03", "#f59e0b", "#fde68a", "#290f02"),
]

def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)

def fetch_ai_background(scene_prompt, seed):
    url = (
        "https://image.pollinations.ai/prompt/"
        + urllib.parse.quote(scene_prompt)
        + f"?width=1000&height=1500&seed={seed}&nologo=true"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; RebToolBox/2.0)"})
    try:
        with urllib.request.urlopen(req, timeout=28) as resp:
            raw = resp.read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width >= 400 and im.height >= 400:
            resample = getattr(Image, "Resampling", Image).LANCZOS
            return ImageOps.fit(im, (1000, 1500), method=resample)
    except Exception as e:
        print(f"AI image fallback triggered (safe): {e}")
    return None

def render_ai_lifestyle(bg, badge, headline, subline, stat_tag):
    overlay = Image.new("RGBA", (1000, 1500), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, 260):
        alpha = int(185 * (1 - y / 260))
        od.line([(0, y), (1000, y)], fill=(8, 12, 24, alpha))
    for y in range(620, 1500):
        alpha = int(242 * min(1.0, (y - 620) / 480))
        od.line([(0, y), (1000, y)], fill=(8, 12, 24, alpha))

    img = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    f_badge = load_font(28, bold=True)
    f_title = load_font(66, bold=True)
    f_sub = load_font(34, bold=False)
    f_cta = load_font(36, bold=True)
    f_url = load_font(26, bold=False)

    draw.rounded_rectangle([58, 56, 460, 120], radius=32, fill="#10b981")
    draw.text((88, 72), badge, fill="#052e16", font=f_badge)
    draw.rounded_rectangle([685, 56, 942, 120], radius=32, fill="#0f172a", outline="#38bdf8", width=2)
    draw.text((718, 72), BRAND_NAME, fill="#ffffff", font=f_badge)

    draw.rounded_rectangle([58, 785, 520, 845], radius=16, fill="#f59e0b")
    draw.text((84, 799), stat_tag.upper(), fill="#1c1917", font=f_badge)

    lines = textwrap.wrap(headline, width=20)[:3]
    y = 870
    for line in lines:
        draw.text((58, y), line, fill="#ffffff", font=f_title)
        y += 82

    sub_lines = textwrap.wrap(subline, width=38)[:2]
    sy = max(1125, y + 18)
    for sl in sub_lines:
        draw.text((58, sy), sl, fill="#cbd5e1", font=f_sub)
        sy += 44

    draw.rounded_rectangle([58, 1255, 942, 1365], radius=24, fill="#4f46e5")
    draw.text((195, 1290), "TRY FREE IN BROWSER ->", fill="#ffffff", font=f_cta)
    draw.text((235, 1405), "sahilansari-ui.github.io/notepress", fill="#cbd5e1", font=f_url)
    return img

def render_before_after(badge, headline, subline, stat_tag):
    img = Image.new("RGB", (1000, 1500), "#f8fafc")
    draw = ImageDraw.Draw(img)

    f_badge = load_font(28, bold=True)
    f_title = load_font(56, bold=True)
    f_lbl = load_font(30, bold=True)
    f_txt = load_font(28, bold=False)
    f_big = load_font(44, bold=True)
    f_cta = load_font(36, bold=True)
    f_url = load_font(26, bold=False)

    # Header band
    draw.rectangle([0, 0, 1000, 340], fill="#0f172a")
    draw.rounded_rectangle([55, 45, 430, 105], radius=30, fill="#312e81", outline="#818cf8", width=2)
    draw.text((82, 60), badge, fill="#c7d2fe", font=f_badge)
    draw.text((715, 60), BRAND_NAME, fill="#94a3b8", font=f_badge)

    lines = textwrap.wrap(headline, width=23)[:3]
    y = 128
    for line in lines:
        draw.text((55, y), line, fill="#ffffff", font=f_title)
        y += 66

    # BEFORE card (Left)
    draw.rounded_rectangle([55, 385, 480, 960], radius=26, fill="#111827", outline="#ef4444", width=5)
    draw.rounded_rectangle([85, 415, 330, 475], radius=14, fill="#dc2626")
    draw.text((108, 429), "BEFORE (BAD)", fill="#ffffff", font=f_lbl)
    # Simulated messy dark slide
    draw.rounded_rectangle([85, 505, 450, 745], radius=14, fill="#020617", outline="#334155", width=2)
    draw.rectangle([110, 535, 425, 610], fill="#000000", outline="#475569", width=1)
    draw.text((125, 558), "[BLACK BOX ERROR]", fill="#ef4444", font=f_txt)
    draw.line([(115, 645), (360, 645)], fill="#fef08a", width=3)
    draw.line([(115, 680), (410, 680)], fill="#67e8f9", width=3)
    draw.line([(115, 715), (300, 715)], fill="#f9a8d4", width=3)
    draw.text((88, 780), "x  Rs.900 Printout", fill="#fca5a5", font=f_txt)
    draw.text((88, 830), "x  Tiny Blurry Text", fill="#fca5a5", font=f_txt)
    draw.text((88, 880), "x  Wastes Ink & Paper", fill="#fca5a5", font=f_txt)

    # AFTER card (Right)
    draw.rounded_rectangle([520, 385, 945, 960], radius=26, fill="#ffffff", outline="#10b981", width=5)
    draw.rounded_rectangle([550, 415, 845, 475], radius=14, fill="#059669")
    draw.text((575, 429), "AFTER (NOTEPRESS)", fill="#ffffff", font=f_lbl)
    # Simulated crisp white A4 sheet
    draw.rounded_rectangle([550, 505, 915, 745], radius=14, fill="#ffffff", outline="#cbd5e1", width=3)
    draw.line([(810, 505), (810, 745)], fill="#94a3b8", width=2)
    for ly in (540, 580, 620, 660, 700):
        draw.line([(575, ly), (785, ly)], fill="#0f172a", width=6)
    draw.text((824, 555), "Notes", fill="#64748b", font=f_url)
    draw.text((552, 780), "✓  Only Rs.90 Cost", fill="#047857", font=f_txt)
    draw.text((552, 830), "✓  Big Jet-Black Ink", fill="#047857", font=f_txt)
    draw.text((552, 880), "✓  Zero Black Boxes", fill="#047857", font=f_txt)

    # Bottom highlight strip
    draw.rounded_rectangle([55, 1005, 945, 1170], radius=24, fill="#e0e7ff", outline="#4f46e5", width=3)
    draw.text((90, 1030), stat_tag, fill="#312e81", font=f_big)
    draw.text((90, 1100), subline[:46], fill="#1e293b", font=f_txt)

    draw.rounded_rectangle([55, 1215, 945, 1335], radius=24, fill="#10b981")
    draw.text((175, 1254), "CONVERT YOUR PDF FREE ->", fill="#052e16", font=f_cta)
    draw.text((235, 1385), "sahilansari-ui.github.io/notepress", fill="#475569", font=f_url)
    return img

def render_white_paper(badge, headline, subline, stat_tag):
    img = Image.new("RGB", (1000, 1500), "#fffef8")
    draw = ImageDraw.Draw(img)

    # Subtle notebook grid lines
    for y in range(80, 1460, 55):
        draw.line([(40, y), (960, y)], fill="#e2e8f0", width=2)
    draw.line([(120, 40), (120, 1460)], fill="#fca5a5", width=3)

    f_badge = load_font(28, bold=True)
    f_title = load_font(64, bold=True)
    f_big = load_font(54, bold=True)
    f_sub = load_font(34, bold=False)
    f_cta = load_font(36, bold=True)
    f_url = load_font(26, bold=False)

    draw.rounded_rectangle([145, 70, 530, 132], radius=16, fill="#0f172a")
    draw.text((172, 85), badge, fill="#fde047", font=f_badge)
    draw.text((730, 85), BRAND_NAME, fill="#475569", font=f_badge)

    # Highlighter bar behind headline
    draw.rectangle([145, 225, 920, 310], fill="#fef08a")
    lines = textwrap.wrap(headline, width=18)[:4]
    y = 220
    for line in lines:
        draw.text((150, y), line, fill="#0f172a", font=f_title)
        y += 82

    # Price-shock callout card
    box_y = max(610, y + 40)
    draw.rounded_rectangle([145, box_y, 925, box_y + 215], radius=24, fill="#0f172a")
    draw.text((185, box_y + 28), "STUDENT MONEY SAVER:", fill="#94a3b8", font=f_badge)
    draw.text((185, box_y + 78), stat_tag, fill="#34d399", font=f_big)
    draw.text((185, box_y + 155), subline[:42], fill="#e2e8f0", font=f_badge)

    bullets = [
        "✓  100% Free — No App Download",
        "✓  Works Directly in Phone Chrome",
        "✓  Zero Login • Zero Watermark",
    ]
    by = box_y + 265
    for b in bullets:
        draw.text((155, by), b, fill="#1e293b", font=f_sub)
        by += 68

    draw.rounded_rectangle([145, 1220, 925, 1335], radius=24, fill="#e11d48")
    draw.text((235, 1256), "OPEN FREE NOTEPRESS ->", fill="#ffffff", font=f_cta)
    draw.text((255, 1385), "sahilansari-ui.github.io/notepress", fill="#475569", font=f_url)
    return img

def render_editorial_bold(seq, badge, headline, subline, stat_tag):
    bg_col, accent_col, light_col, box_col = THEMES[seq % len(THEMES)]
    img = Image.new("RGB", (1000, 1500), bg_col)
    draw = ImageDraw.Draw(img)

    f_badge = load_font(30, bold=True)
    f_title = load_font(66, bold=True)
    f_big = load_font(46, bold=True)
    f_sub = load_font(34, bold=False)
    f_cta = load_font(36, bold=True)
    f_url = load_font(26, bold=False)

    draw.rounded_rectangle([32, 32, 968, 1468], radius=38, outline=accent_col, width=5)
    draw.rounded_rectangle([72, 82, 520, 152], radius=35, fill=box_col, outline=accent_col, width=2)
    draw.text((102, 100), badge, fill=light_col, font=f_badge)
    draw.text((690, 100), BRAND_NAME, fill="#cbd5e1", font=f_badge)

    lines = textwrap.wrap(headline, width=18)[:4]
    y = 220
    for line in lines:
        draw.text((76, y), line, fill="#ffffff", font=f_title)
        y += 86

    cy = max(620, y + 35)
    draw.rounded_rectangle([72, cy, 928, cy + 200], radius=24, fill=box_col, outline=light_col, width=3)
    draw.text((108, cy + 32), stat_tag, fill=light_col, font=f_big)
    draw.text((108, cy + 112), subline[:42], fill="#ffffff", font=f_sub)

    bullets = [
        "✓  Zero Black Boxes on White Cards",
        "✓  Big Highlighter-Safe Bold Text",
        "✓  Instant A4 Real-Size Preview",
    ]
    by = cy + 255
    for b in bullets:
        draw.text((86, by), b, fill="#e2e8f0", font=f_sub)
        by += 72

    draw.rounded_rectangle([72, 1220, 928, 1335], radius=24, fill=accent_col)
    draw.text((200, 1256), "TRY FREE TOOL NOW ->", fill="#ffffff", font=f_cta)
    draw.text((235, 1385), "sahilansari-ui.github.io/notepress", fill="#94a3b8", font=f_url)
    return img

def build_post():
    os.makedirs("pins", exist_ok=True)
    ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
    today = ist_now.date()

    if ist_now.hour < 12:
        slot = 0
    elif ist_now.hour < 17:
        slot = 1
    else:
        slot = 2

    day_num = max(0, (today - START_DATE).days)
    seq = (day_num * 3 + slot) % (len(TOPICS) * len(HOOKS))

    slug, topic_name, badge, subline, stat_tag = TOPICS[seq % len(TOPICS)]
    hook_title_tmpl, hook_desc_tmpl = HOOKS[(seq // len(TOPICS)) % len(HOOKS)]

    headline = hook_title_tmpl.format(topic=topic_name)
    hook_desc = hook_desc_tmpl.format(topic=topic_name)

    d_str = today.strftime("%Y%m%d")
    filename = f"auto_{d_str}_{slot + 1}.jpg"
    out_path = os.path.join("pins", filename)

    style_idx = seq % 4
    img = None
    if style_idx == 0:
        scene = AI_SCENES[(seq // 4) % len(AI_SCENES)]
        bg = fetch_ai_background(scene, seed=1000 + seq * 37)
        if bg is not None:
            img = render_ai_lifestyle(bg, badge, headline, subline, stat_tag)
    if img is None:
        if style_idx == 1:
            img = render_before_after(badge, headline, subline, stat_tag)
        elif style_idx == 2:
            img = render_white_paper(badge, headline, subline, stat_tag)
        else:
            img = render_editorial_bold(seq, badge, headline, subline, stat_tag)

    img.save(out_path, "JPEG", quality=88, optimize=True)

    # Clean up old auto_*.jpg files (>5 days) to keep repo lightweight
    cutoff = today - timedelta(days=5)
    for fname in os.listdir("pins"):
        if fname.startswith("auto_") and fname.endswith(".jpg") and fname != filename:
            parts = fname.split("_")
            if len(parts) >= 2 and len(parts[1]) == 8 and parts[1].isdigit():
                try:
                    fdate = datetime.strptime(parts[1], "%Y%m%d").date()
                    if fdate < cutoff:
                        os.remove(os.path.join("pins", fname))
                except ValueError:
                    pass

    page_url = f"{BASE_URL}/pages/{slug}.html"
    pin_link = f"{page_url}?utm_source=pinterest&utm_medium=auto&post={d_str}_{slot + 1}"
    img_url = f"{BASE_URL}/pins/{filename}"

    opener = TG_OPENERS[seq % len(TG_OPENERS)]
    tg_caption = (
        f"{opener}\n\n"
        f"📌 <b>{headline}</b>\n\n"
        f"✨ {hook_desc}\n\n"
        f"✅ {subline}\n"
        f"✅ <b>{stat_tag}</b> • Zero Black Boxes\n"
        f"✅ 100% Free • No App • Phone Chrome Ready\n\n"
        f"👇 <b>Neeche button dabakar abhi free try karo!</b>"
    )

    pin_desc = (
        f"{headline}. {hook_desc} {subline} ({stat_tag}). "
        f"100% Free browser tool by {BRAND_NAME} (NotePress Pro) for NEET, JEE, PW, Allen, "
        f"Unacademy, SSC, UPSC & Board students. #StudyNotes #NEET #JEE #SSC #StudentHacks #RebToolBox"
    )

    meta = {
        "site": "notepress",
        "seq": seq,
        "generated_at": ist_now.isoformat(),
        "title": headline[:100],
        "description": pin_desc[:500],
        "link": pin_link,
        "page_url": page_url,
        "image_url": img_url,
        "image_path": out_path,
        "alt_text": f"{headline} - {BRAND_NAME} Free Printable Notes Tool"[:500],
        "telegram_caption": tg_caption[:1000],
    }
    with open("last_post.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"Built post #{seq + 1} (style {style_idx}): {out_path}")

def send_telegram_photo(token, chat_id, meta):
    boundary = "----RebToolBoxBoundary987654321"
    reply_markup = json.dumps({
        "inline_keyboard": [
            [{"text": "🚀 Open Free NotePress Tool", "url": meta["page_url"]}],
            [{"text": "🖼️ Free Sarkari Photo Resizer", "url": RESIZER_URL}],
        ]
    })

    fields = {
        "chat_id": chat_id,
        "caption": meta["telegram_caption"],
        "parse_mode": "HTML",
        "reply_markup": reply_markup,
    }

    parts = []
    for k, v in fields.items():
        parts.append(f"--{boundary}\r\n".encode("utf-8"))
        parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8"))
        parts.append(f"{v}\r\n".encode("utf-8"))

    with open(meta["image_path"], "rb") as img_f:
        img_bytes = img_f.read()

    parts.append(f"--{boundary}\r\n".encode("utf-8"))
    parts.append(b'Content-Disposition: form-data; name="photo"; filename="post.jpg"\r\n')
    parts.append(b"Content-Type: image/jpeg\r\n\r\n")
    parts.append(img_bytes)
    parts.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))

    body = b"".join(parts)
    url = f"https://api.telegram.org/bot{token}/sendPhoto"
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("Telegram Photo+Buttons sent:", resp.status)

def wait_for_image_live(img_url, max_wait=90):
    print(f"Waiting for GitHub Pages to serve: {img_url}")
    deadline = time.time() + max_wait
    while time.time() < deadline:
        try:
            req = urllib.request.Request(img_url, method="HEAD", headers={"User-Agent": "RebToolBox/2.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    print("Image is LIVE on GitHub Pages (200 OK)!")
                    return True
        except Exception:
            pass
        time.sleep(5)
    print("Warning: GitHub Pages wait timed out, proceeding with webhook.")
    return False

def send_make_webhook(webhook_url, meta):
    payload = json.dumps({
        "site": meta["site"],
        "title": meta["title"],
        "description": meta["description"],
        "link": meta["link"],
        "image_url": meta["image_url"],
        "alt_text": meta["alt_text"],
    }).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "RebToolBox/2.0"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        print("Make.com Webhook triggered:", resp.status)

def publish_post():
    with open("last_post.json", "r", encoding="utf-8") as f:
        meta = json.load(f)

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    webhook_url = os.environ.get("MAKE_WEBHOOK_URL", "").strip()

    if not token or not chat_id:
        print("ERROR: TELEGRAM_BOT_TOKEN ya TELEGRAM_CHAT_ID missing hai.")
        sys.exit(1)

    send_telegram_photo(token, chat_id, meta)

    if webhook_url:
        wait_for_image_live(meta["image_url"])
        send_make_webhook(webhook_url, meta)
    else:
        print("ERROR: MAKE_WEBHOOK_URL secret missing hai.")
        sys.exit(1)

if __name__ == "__main__":
    if "--build" in sys.argv:
        build_post()
    elif "--publish" in sys.argv:
        publish_post()
    else:
        build_post()
        publish_post()
