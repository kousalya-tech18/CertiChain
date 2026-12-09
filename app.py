from home_animation import css as animation_css, html as animation_html
import textwrap
import qrcode
from io import BytesIO
import streamlit as st
import hashlib
import json
from datetime import date
import database
import blockchain
import auth
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader

def generate_certificate_pdf(certificate, qr_image_bytes, template_name=None):
    import os
    import math
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfbase.ttfonts import TTFont

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)

    # ------------------------------------------------------------------
    # Colours (taken from the reference design)
    # ------------------------------------------------------------------
    background = HexColor("#ECEDF1")
    white = HexColor("#FFFFFF")
    ink = HexColor("#1B1D24")
    dark = HexColor("#2B2D37")
    gold = HexColor("#D4A017")
    light_gold = HexColor("#F3D27A")
    deep_gold = HexColor("#8C5E00")
    soft_gold = HexColor("#B8860B")
    tail_brown = HexColor("#6B4500")

    student = str(certificate["student_name"])
    course = str(certificate["course"])
    institution = str(certificate["institution"])
    cert_type = str(certificate["certificate_type"])
    issue_date = str(certificate["issue_date"])
    cert_id = str(certificate["certificate_id"])
    cert_hash = str(certificate["hash"])
    import json

    verification_data = {
        "certificate_id": cert_id,
        "student_name": student,
        "institution": institution,
        "course": course,
        "certificate_type": cert_type,
        "issue_date": issue_date,
        "certificate_hash": cert_hash
    }

    pdf.setSubject(
        "CERTICHAIN|" + json.dumps(verification_data)
    )

    pdf.setTitle("Certificate - " + cert_id)

    # ------------------------------------------------------------------
    # Optional script font for the recipient name.
    # Put a .ttf (e.g. GreatVibes-Regular.ttf or PinyonScript-Regular.ttf)
    # in a "fonts" folder next to this file. If none is found we fall back
    # to the built-in Times-Italic so nothing breaks.
    # ------------------------------------------------------------------
    name_font = "Times-Italic"
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base_dir = os.getcwd()
    for font_file in (
        "GreatVibes-Regular.ttf",
        "PinyonScript-Regular.ttf",
        "Allura-Regular.ttf",
        "Parisienne-Regular.ttf",
    ):
        font_path = os.path.join(base_dir, "fonts", font_file)
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont("CertScript", font_path))
                name_font = "CertScript"
                break
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Coordinate helpers: the layout was traced from the reference image
    # (certificate area x 88..1212, y 92..893), so these map those pixel
    # positions onto the A4 landscape page.
    # ------------------------------------------------------------------
    sx = width / 1124.0
    sy = height / 801.0

    def X(x):
        return (x - 88) * sx

    def Y(y):
        return height - (y - 92) * sy

    def spaced(text, font, size, cx, y, char_space=0.0):
        """Centered text with letter spacing."""
        w = stringWidth(text, font, size) + char_space * (len(text) - 1)
        t = pdf.beginText(cx - w / 2, y)
        t.setFont(font, size)
        t.setCharSpace(char_space)
        t.textOut(text)
        pdf.drawText(t)

    def fit_size(text, font, max_size, min_size, max_w, char_space=0.0):
        size = max_size
        while size > min_size and (
            stringWidth(text, font, size) + char_space * (len(text) - 1) > max_w
        ):
            size -= 0.5
        return size

    def gold_gradient(path, x0, y0, x1, y1):
        """Fill a path with a metallic gold gradient."""
        pdf.saveState()
        pdf.clipPath(path, stroke=0, fill=0)
        pdf.linearGradient(
            x0, y0, x1, y1,
            [deep_gold, gold, light_gold, gold, deep_gold],
            [0, 0.25, 0.5, 0.75, 1],
            extend=True,
        )
        pdf.restoreState()

    # ------------------------------------------------------------------
    # Background with soft low-poly shapes
    # ------------------------------------------------------------------
    pdf.setFillColor(background)
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    polys = [
        ([(0, 1), (0.35, 1), (0.12, 0.45)], white, 0.55),
        ([(0.35, 1), (0.75, 1), (0.5, 0.55)], HexColor("#DADCEB"), 0.35),
        ([(0.75, 1), (1, 1), (1, 0.4)], white, 0.5),
        ([(0, 0.45), (0.12, 0.45), (0, 0.1)], HexColor("#D5D8E8"), 0.30),
        ([(1, 0.4), (0.8, 0.7), (0.62, 0.3)], HexColor("#D5D8E8"), 0.28),
        ([(0.2, 0.9), (0.5, 0.55), (0.1, 0.4)], white, 0.30),
    ]
    for pts, colour, alpha in polys:
        p = pdf.beginPath()
        p.moveTo(pts[0][0] * width, pts[0][1] * height)
        for px, py in pts[1:]:
            p.lineTo(px * width, py * height)
        p.close()
        pdf.setFillColor(colour)
        pdf.setFillAlpha(alpha)
        pdf.drawPath(p, fill=1, stroke=0)
    pdf.setFillAlpha(1)

    # ------------------------------------------------------------------
    # Thin black frame (its lower part is hidden behind the footer waves)
    # ------------------------------------------------------------------
    pdf.setStrokeColor(ink)
    pdf.setLineWidth(0.9)
    pdf.rect(
        X(155), Y(790),
        X(1145) - X(155), Y(158) - Y(790),
        fill=0, stroke=1,
    )

    # ------------------------------------------------------------------
    # Gold ribbon (tails first, then the main band)
    # ------------------------------------------------------------------
    def tail(mirror):
        def tx(x):
            return X(1300 - x) if mirror else X(x)

        p = pdf.beginPath()
        p.moveTo(tx(448), Y(158))
        p.curveTo(tx(410), Y(158), tx(384), Y(172), tx(388), Y(192))
        p.curveTo(tx(394), Y(218), tx(432), Y(242), tx(474), Y(266))
        p.lineTo(tx(522), Y(234))
        p.lineTo(tx(448), Y(206))
        p.close()
        pdf.setFillColor(deep_gold)
        pdf.drawPath(p, fill=1, stroke=0)

        # darker inner fold
        f = pdf.beginPath()
        f.moveTo(tx(448), Y(206))
        f.lineTo(tx(522), Y(234))
        f.lineTo(tx(474), Y(266))
        f.lineTo(tx(452), Y(240))
        f.close()
        pdf.setFillColor(tail_brown)
        pdf.drawPath(f, fill=1, stroke=0)

    tail(False)
    tail(True)

    band = pdf.beginPath()
    band.moveTo(X(430), Y(148))
    band.curveTo(X(520), Y(186), X(780), Y(186), X(870), Y(148))
    band.lineTo(X(872), Y(206))
    band.curveTo(X(780), Y(244), X(520), Y(244), X(432), Y(206))
    band.close()
    gold_gradient(band, X(430), 0, X(872), 0)
    pdf.setStrokeColor(deep_gold)
    pdf.setLineWidth(0.6)
    pdf.drawPath(band, fill=0, stroke=1)

    # Curved "CERTIFICATE" text that follows the ribbon
    def bez(t, p0, p1, p2, p3):
        u = 1 - t
        x = (u ** 3 * p0[0] + 3 * u * u * t * p1[0]
             + 3 * u * t * t * p2[0] + t ** 3 * p3[0])
        y = (u ** 3 * p0[1] + 3 * u * u * t * p1[1]
             + 3 * u * t * t * p2[1] + t ** 3 * p3[1])
        return x, y

    mid = [
        (X(431), Y(177)), (X(520), Y(215)),
        (X(780), Y(215)), (X(870), Y(177)),
    ]
    samples = [bez(i / 300.0, *mid) for i in range(301)]
    cum = [0.0]
    for i in range(1, len(samples)):
        cum.append(cum[-1] + math.dist(samples[i], samples[i - 1]))
    arc_len = cum[-1]

    ribbon_text = "CERTIFICATE"
    ribbon_font = "Times-Bold"
    cs = 2.5
    target_w = 230.0
    ribbon_size = (target_w - cs * (len(ribbon_text) - 1)) / stringWidth(
        ribbon_text, ribbon_font, 1
    )
    total_w = stringWidth(ribbon_text, ribbon_font, ribbon_size) + cs * (
        len(ribbon_text) - 1
    )
    pos = (arc_len - total_w) / 2.0
    pdf.setFillColor(ink)
    for ch in ribbon_text:
        cw = stringWidth(ch, ribbon_font, ribbon_size)
        centre = pos + cw / 2.0
        idx = min(range(len(cum)), key=lambda k: abs(cum[k] - centre))
        i0 = max(idx - 1, 0)
        i1 = min(idx + 1, len(samples) - 1)
        angle = math.degrees(
            math.atan2(samples[i1][1] - samples[i0][1],
                       samples[i1][0] - samples[i0][0])
        )
        pdf.saveState()
        pdf.translate(samples[idx][0], samples[idx][1])
        pdf.rotate(angle)
        pdf.setFont(ribbon_font, ribbon_size)
        pdf.drawCentredString(0, -ribbon_size * 0.33, ch)
        pdf.restoreState()
        pos += cw + cs

    # ------------------------------------------------------------------
    # "OF ACHIEVEMENT" + underline
    # ------------------------------------------------------------------
    pdf.setFillColor(ink)
    spaced("OF ACHIEVEMENT", "Helvetica-Bold", 13, width / 2, Y(278), 0.6)
    pdf.setStrokeColor(ink)
    pdf.setLineWidth(1.4)
    pdf.line(X(549), Y(291), X(752), Y(291))

    # ------------------------------------------------------------------
    # Presentation text
    # ------------------------------------------------------------------
    line1 = "THIS CERTIFICATE IS PROUDLY PRESENTED"
    line2 = "FOR HONORABLE ACHIEVEMENT TO"
    pres_size = fit_size(line1, "Times-Roman", 16, 10, 450, 0.8)
    pdf.setFillColor(ink)
    spaced(line1, "Times-Roman", pres_size, width / 2, Y(337), 0.8)
    spaced(line2, "Times-Roman", pres_size, width / 2, Y(371), 0.8)

    # ------------------------------------------------------------------
    # Recipient name (script style) + underline
    # ------------------------------------------------------------------
    name_max = 44 if name_font == "CertScript" else 36
    name_size = fit_size(student, name_font, name_max, 16, width - 240)
    pdf.setFillColor(ink)
    pdf.setFont(name_font, name_size)
    pdf.drawCentredString(width / 2, Y(468), student)

    pdf.setStrokeColor(ink)
    pdf.setLineWidth(0.8)
    pdf.line(X(330), Y(484), X(972), Y(484))

    # ------------------------------------------------------------------
    # Course / certificate type
    # ------------------------------------------------------------------
    course_text = course if course else cert_type
    course_size = fit_size(course_text, "Helvetica-Bold", 15, 9, width - 240, 0.3)
    pdf.setFillColor(ink)
    spaced(course_text, "Helvetica-Bold", course_size, width / 2, Y(530), 0.3)

    # Description + institution (3 small lines like the reference)
    desc_lines = [
        "IN RECOGNITION OF SUCCESSFUL COMPLETION AND ACHIEVEMENT.",
        "THIS CERTIFICATE IS AWARDED WITH APPRECIATION AND DISTINCTION.",
        institution.upper(),
    ]
    for text, baseline in zip(desc_lines, (Y(556), Y(579), Y(602))):
        size = fit_size(text, "Times-Roman", 9, 6, width - 260, 0.3)
        spaced(text, "Times-Roman", size, width / 2, baseline, 0.3)

    # ------------------------------------------------------------------
    # Footer waves
    # ------------------------------------------------------------------
    segs = [
        ((88, 686), (190, 650), (300, 640), (400, 672)),
        ((400, 672), (500, 704), (600, 700), (650, 628)),
        ((650, 628), (700, 700), (800, 704), (900, 672)),
        ((900, 672), (1000, 640), (1110, 650), (1212, 686)),
    ]

    def pt(p, dy):
        return X(p[0]), Y(p[1] + dy)

    def wave_forward(path, dy, start_with_move):
        x, y = pt(segs[0][0], dy)
        if start_with_move:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)
        for _, c1, c2, p3 in segs:
            x1, y1 = pt(c1, dy)
            x2, y2 = pt(c2, dy)
            x3, y3 = pt(p3, dy)
            path.curveTo(x1, y1, x2, y2, x3, y3)

    def wave_reverse(path, dy):
        x, y = pt(segs[-1][3], dy)
        path.lineTo(x, y)
        for p0, c1, c2, _ in reversed(segs):
            x1, y1 = pt(c2, dy)
            x2, y2 = pt(c1, dy)
            x3, y3 = pt(p0, dy)
            path.curveTo(x1, y1, x2, y2, x3, y3)

    def fill_below(dy, colour=None, metallic=False):
        p = pdf.beginPath()
        wave_forward(p, dy, True)
        p.lineTo(width, 0)
        p.lineTo(0, 0)
        p.close()
        if metallic:
            gold_gradient(p, 0, 0, width, 0)
        else:
            pdf.setFillColor(colour)
            pdf.drawPath(p, fill=1, stroke=0)

    def stripe(dy_top, dy_bottom):
        p = pdf.beginPath()
        wave_forward(p, dy_top, True)
        wave_reverse(p, dy_bottom)
        p.close()
        gold_gradient(p, 0, 0, width, 0)

    fill_below(0, metallic=True)     # thin gold edge on top
    fill_below(7, colour=white)      # white separation line
    fill_below(14, colour=dark)      # dark footer body
    stripe(58, 82)                   # wide gold stripe
    stripe(88, 91)                   # fine gold line under it

    # ------------------------------------------------------------------
    # Date and signature
    # ------------------------------------------------------------------
    pdf.setFillColor(white)
    spaced(issue_date, "Helvetica", 8.5, X(424), Y(826), 0.4)
    spaced("DATE", "Helvetica-Bold", 8, X(424), Y(852), 0.8)

    pdf.setStrokeColor(white)
    pdf.setLineWidth(0.8)
    pdf.line(X(808), Y(826), X(972), Y(826))
    spaced("AUTHORIZED SIGNATURE", "Helvetica-Bold", 7, X(890), Y(852), 0.6)

    # ------------------------------------------------------------------
    # QR code
    # ------------------------------------------------------------------
    qr = ImageReader(BytesIO(qr_image_bytes))
    qr_size = 47
    qr_x = width - 85
    qr_y = 28

    pdf.setFillColor(white)
    pdf.rect(
        qr_x - 4, qr_y - 4,
        qr_size + 8, qr_size + 8,
        fill=1, stroke=0
    )
    pdf.drawImage(
        qr, qr_x, qr_y,
        width=qr_size, height=qr_size,
        preserveAspectRatio=True,
        mask="auto"
    )

    # Certificate ID and blockchain hash
    pdf.setFillColor(white)
    pdf.setFont("Helvetica", 5.5)
    pdf.drawCentredString(width / 2, 17, "ID: " + cert_id[:40])
    pdf.setFont("Courier", 4.5)
    pdf.drawCentredString(width / 2, 8, "HASH: " + cert_hash[:90])

    pdf.save()
    buffer.seek(0)

    return buffer.getvalue()

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="CertiChain",
    page_icon="📊",
    layout="wide"
)
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
database.create_table()

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

/* Main page background */
.stApp {
    background: #EAF4EE !important;
}

/* Main text */
.main h1, .main h2, .main h3,
.main p, .main label {
    color: #183B2B;
}

/* Hero banner */
.cert-hero {
    background: linear-gradient(120deg, #12372A, #198754);
    padding: 35px;
    border-radius: 15px;
}

.cert-hero h1,
.cert-hero h3,
.cert-hero p {
    color: white !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #12372A !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Input fields */
.stTextInput input,
.stDateInput input,
.stTextArea textarea {
    background: #F1F8F3 !important;
    color: #12372A !important;
}

/* Dropdown */
div[data-baseweb="select"] > div {
    background: #F1F8F3 !important;
    color: #12372A !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: #198754 !important;
    color: white !important;
    border: 1px solid #146C43 !important;
    border-radius: 8px;
}

/* Metrics */
[data-testid="stMetric"] {
    background: #DCEFE2 !important;
    padding: 18px;
    border-radius: 10px;
    border: 1px solid #B7D7C3;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------

if "certificates" not in st.session_state:
    st.session_state.certificates = {}

# ---------------- HELPER FUNCTIONS ----------------

def generate_hash(certificate_data):
    data = json.dumps(certificate_data, sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def generate_certificate_id():
    certificates = database.get_all_certificates()

    numbers = [
        int(cert["certificate_id"].split("-")[1])
        for cert in certificates
        if cert["certificate_id"].startswith("CERT-")
    ]

    number = max(numbers, default=1000) + 1

    if not blockchain.is_blockchain_connected():
        raise RuntimeError("Blockchain is not connected.")

    while True:
        certificate_id = f"CERT-{number}"

        try:
            existing_hash = blockchain.get_certificate_hash(certificate_id)
            if existing_hash:
                number += 1
                continue
        except Exception:
            pass

        return certificate_id
def admin_login():
    st.title(" Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if auth.verify_admin(username, password):
            st.session_state.admin_logged_in = True
            st.success("Login successful!")
            st.rerun()
        else:
            st.error("Invalid username or password")

# ---------------- SIDEBAR NAVIGATION ----------------
if "started" not in st.session_state:
    st.session_state.started = bool(st.query_params.get("certificate_id"))

st.sidebar.title("🔐 CertiChain")
st.sidebar.caption("Certificate Verification System")

if st.session_state.started:

    page = st.sidebar.radio(
        "Navigation",
        [
            "Home",
            "Admin Dashboard",
            "Register Certificate",
            "Verify Certificate"
        ],
        index=3 if st.query_params.get("certificate_id") else 0
    )
    if st.session_state.get("admin_logged_in", False):
        if st.sidebar.button("Logout", key="admin_logout"):
            st.session_state.admin_logged_in = False
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "Secure certificate verification using blockchain technology."
    )

else:
    page = "Welcome"

# ---------------- HOME PAGE ----------------
if page == "Welcome":

    from urllib.parse import quote

    ref_dots = [
        (217, 222), (238, 196), (246, 220), (235, 247), (266, 123),
        (307, 313), (299, 347), (311, 343), (327, 336), (319, 370), (331, 366),
        (438, 168), (447, 193), (426, 297), (442, 318), (462, 359),
        (541, 188), (525, 329), (533, 366),
        (621, 88), (630, 116), (638, 196), (646, 225), (607, 247),
        (728, 339), (742, 348), (752, 323),
        (813, 180), (831, 147), (823, 205), (846, 208), (861, 231), (851, 256),
        (902, 146), (959, 250), (971, 222), (981, 299), (994, 266), (951, 293),
    ]

    svg_head = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" '
        'viewBox="0 0 1000 600">'
        '<defs>'
        '<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="0" y2="460">'
        '<stop offset="0" stop-color="#19E6A1" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</linearGradient>'
        '<radialGradient id="g">'
        '<stop offset="0" stop-color="#7DFFD0" stop-opacity="0.95"/>'
        '<stop offset="0.35" stop-color="#19E6A1" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
    )

    def make_svg(parts):
        return "data:image/svg+xml," + quote(svg_head + "".join(parts) + "</svg>", safe="")

    # same drawing as before, split into depth layers (stems / waves / glows)
    stem_groups = [[], [], [], []]
    for i, (px, py) in enumerate(ref_dots):
        x = (px - 147) / 921 * 1000
        y = (py - 49) / 611 * 600
        op = 0.28 if 330 < x < 670 else 1
        stem_groups[i % 4].append(
            f'<g opacity="{op}">'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="460" '
            f'stroke="url(#l)" stroke-width="1"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2AF5B0"/>'
            f'</g>'
        )

    wave_layers = []
    for opacity, dy in [(0.65, 0), (0.5, 14), (0.38, 28), (0.26, 42)]:
        wave_layers.append([
            f'<path d="M-20 {540 + dy} C 140 {400 + dy}, 300 {380 + dy}, 430 {470 + dy} '
            f'S 600 {560 + dy}, 700 {450 + dy} S 900 {380 + dy}, 1020 {500 + dy}" '
            f'fill="none" stroke="#19E6A1" stroke-opacity="{opacity}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0.1 5"/>'
        ])

    orb_groups = [[], []]
    for j, (cx, cy, r) in enumerate([(40, 490, 30), (150, 560, 34), (430, 500, 28), (505, 575, 40),
                                     (640, 520, 46), (790, 545, 26), (870, 520, 30), (960, 585, 34)]):
        orb_groups[j % 2].append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)"/>')

    # (svg parts, depth z, animation, seconds, delay)
    layer_specs = (
        [(stem_groups[0], -360, "bob", 7.0, 0), (stem_groups[1], -220, "bob", 5.5, -2),
         (stem_groups[2], -90, "bob", 6.5, -4), (stem_groups[3], 60, "bob", 4.5, -1)]
        + [(wave_layers[0], -200, "wave", 5.0, 0), (wave_layers[1], -140, "wave", 5.6, -1),
           (wave_layers[2], -80, "wave", 6.2, -2), (wave_layers[3], -20, "wave", 6.8, -3)]
        + [(orb_groups[0], -120, "pulse", 3.5, 0), (orb_groups[1], 40, "pulse", 4.5, -2)]
    )

    layer_css = ""
    layer_html = ""
    for k, (parts, z, anim, dur, delay) in enumerate(layer_specs):
        s = round((900 - z) / 900 * 1.1, 3)
        layer_css += (
            f'.cc3d-l{k}{{background-image:url("{make_svg(parts)}");--z:{z}px;--s:{s};'
            f'animation:cc3d-{anim} {dur}s ease-in-out {delay}s infinite alternate;}}\n'
        )
        layer_html += f'<div class="cc3d-layer cc3d-l{k}"></div>'

    welcome_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap');

    html, body {
        background: #00030D !important;
    }
    html body .stApp {
        background:
            radial-gradient(ellipse 65% 45% at 50% 100%, rgba(25, 230, 161, 0.55), rgba(25, 230, 161, 0) 70%),
            linear-gradient(180deg, #00030D 0%, #00111B 60%, #002B25 100%) !important;
        background-attachment: fixed !important;
    }
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    .main, .block-container {
        background: transparent !important;
    }

    /* pull everything up: less empty space at the top of the page */
    html body .stApp .block-container,
    html body .stApp [data-testid="stMainBlockContainer"] {
        padding-top: 1rem !important;
    }

    [data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stHeader"] *, [data-testid="stToolbar"] * {
        color: #E3E3E3 !important;
        fill: #E3E3E3 !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #00070F 0%, #00141A 55%, #00231D 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.12);
    }
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"] {
        background: transparent !important;
    }

    .cc-hero {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-start;
        gap: 12px;
        text-align: center;
        padding: 16px 16px 0 16px;
    }
    .cc-hero, .cc-hero * {
        font-family: klarheit, 'Geist', 'Times New Roman', sans-serif !important;
    }
    .cc-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 4px 12px;
        border-radius: 9999px;
        border: 1px solid rgba(255, 255, 255, 0.24);
        background: rgba(255, 255, 255, 0.06);
        color: #E3E3E3 !important;
        font-size: 14px;
        line-height: 22.4px;
        font-weight: 500;
    }
    .cc-dot { width: 8px; height: 8px; border-radius: 9999px; display: inline-block; }
    .cc-title {
        margin: 0;
        color: #FFFFFF !important;
        font-size: 56px;
        line-height: 64px;
        font-weight: 600;
    }
    .cc-subtitle {
        margin: 0;
        color: #E3E3E3 !important;
        font-size: 20px;
        line-height: 28px;
        font-weight: 500;
    }
    .cc-lead {
        margin: 0;
        color: #C5C5C5 !important;
        font-size: 16px;
        line-height: 24px;
        font-weight: 400;
    }
    .cc-chips {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 8px;
        margin-top: 8px;
    }
    @media (max-width: 640px) {
        .cc-hero { padding-top: 16px; }
        .cc-title { font-size: 30px; line-height: 32px; }
    }

    /* Let's Go button: smaller */
    .st-key-welcome_start { margin-top: 8px; }
    .stApp .st-key-welcome_start button {
        background: #FFFFFF !important;
        color: #101010 !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 9999px !important;
        padding: 10px 24px !important;
        min-height: 44px;
        font-family: klarheit, 'Geist', 'Times New Roman', sans-serif;
        font-size: 16px;
        line-height: 24px;
        font-weight: 600;
        box-shadow: rgba(18, 18, 18, 0.08) 0px 0px 2px 0px, rgba(18, 18, 18, 0.04) 0px 1px 1px 0px;
        transition: color 0.15s cubic-bezier(0.4, 0, 0.2, 1),
                    background-color 0.15s cubic-bezier(0.4, 0, 0.2, 1),
                    border-color 0.15s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .stApp .st-key-welcome_start button p { color: inherit !important; font-size: 16px; font-weight: 600; margin: 0; }
    .stApp .st-key-welcome_start button:hover {
        background: #E3E3E3 !important;
        border-color: #E3E3E3 !important;
        color: #101010 !important;
    }
    .stApp .st-key-welcome_start button:focus-visible {
        outline: 2px solid #5AA9D6 !important;
        outline-offset: 2px !important;
    }
    .stApp .st-key-welcome_start button:active {
        background: #C5C5C5 !important;
        border-color: #C5C5C5 !important;
    }
    .stApp .st-key-welcome_start button:disabled {
        background: #737373 !important;
        border-color: #737373 !important;
        color: #E3E3E3 !important;
        cursor: not-allowed;
    }

    /* ================= 3D ONLY (colours unchanged) ================= */
    .cc3d {
        position: fixed; inset: 0; z-index: 0; overflow: hidden;
        pointer-events: none; perspective: 900px; perspective-origin: 50% 45%;
    }
    .cc3d-scene {
        position: absolute; inset: 0; transform-style: preserve-3d;
        animation: cc3d-cam 12s ease-in-out infinite alternate;
    }
    .cc3d-layer {
        position: absolute; inset: 0;
        background-position: center bottom; background-size: cover; background-repeat: no-repeat;
        transform-origin: 50% 100%;
        transform: translateZ(var(--z)) scale(var(--s));
    }
    @keyframes cc3d-cam {
        from { transform: rotateY(-5deg) rotateX(1.5deg); }
        to   { transform: rotateY(5deg) rotateX(-1deg); }
    }
    @keyframes cc3d-bob {
        from { transform: translateZ(var(--z)) scale(var(--s)) translateY(-2vh); }
        to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(2.2vh); }
    }
    @keyframes cc3d-wave {
        from { transform: translateZ(var(--z)) scale(var(--s)) translateY(0) scaleY(1); }
        to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(-3vh) scaleY(1.08); }
    }
    @keyframes cc3d-pulse {
        from { opacity: .55; transform: translateZ(var(--z)) scale(var(--s)) scale(.92); }
        to   { opacity: 1;   transform: translateZ(var(--z)) scale(var(--s)) scale(1.1); }
    }

    /* content stays above the 3D layers */
    .cc-hero, [data-testid="stHorizontalBlock"] { position: relative; z-index: 2; }

    .cc-hero { perspective: 900px; }
    .cc-chips { perspective: 600px; }
    .cc-hero > .cc-pill { animation: cc3d-pill 5s ease-in-out infinite alternate; }
    .cc-title {
        text-shadow: 1px 1px 0 #0c2a24, 2px 2px 0 #0a231e, 3px 3px 0 #081c18, 4px 4px 0 #061612,
                     0 10px 26px rgba(0, 0, 0, 0.55);
        animation: cc3d-title 7s ease-in-out infinite alternate;
    }
    .cc-subtitle { animation: cc3d-sub 6s ease-in-out infinite alternate; }
    .cc-lead { animation: cc3d-lead 5s ease-in-out infinite alternate; }
    .cc-chips .cc-pill { animation: cc3d-chip 3.6s ease-in-out infinite alternate; }
    .cc-chips .cc-pill:nth-child(2) { animation-delay: -1.2s; }
    .cc-chips .cc-pill:nth-child(3) { animation-delay: -2.4s; }
    .st-key-welcome_start { animation: cc3d-btn 3s ease-in-out infinite alternate; }
    @keyframes cc3d-pill  { from { transform: translateZ(0) rotateX(8deg); }  to { transform: translateZ(40px) rotateX(-8deg); } }
    @keyframes cc3d-title { from { transform: translateZ(10px) rotateY(-14deg) rotateX(4deg); } to { transform: translateZ(70px) rotateY(14deg) rotateX(-3deg); } }
    @keyframes cc3d-sub   { from { transform: translateZ(0) rotateX(10deg); } to { transform: translateZ(50px) rotateX(-6deg); } }
    @keyframes cc3d-lead  { from { transform: translateZ(0) translateY(-3px); } to { transform: translateZ(30px) translateY(3px); } }
    @keyframes cc3d-chip  { from { transform: translateZ(0) translateY(-4px) rotateY(-14deg); } to { transform: translateZ(40px) translateY(4px) rotateY(14deg); } }
    @keyframes cc3d-btn   { from { transform: translateY(-3px); } to { transform: translateY(4px); } }
    @media (prefers-reduced-motion: reduce) {
        .cc3d *, .cc-hero *, .st-key-welcome_start { animation: none !important; }
    }
    __LAYER_CSS__
    </style>
    """.replace("__LAYER_CSS__", layer_css)

    st.markdown(welcome_css, unsafe_allow_html=True)

    st.markdown("""
<div class="cc3d"><div class="cc3d-scene">__LAYERS__</div></div>
<div class="cc-hero">
<span class="cc-pill"><span class="cc-dot" style="background:#5AA9D6;"></span>Blockchain-Based Certificate Verification System</span>
<h1 class="cc-title">🔐 CertiChain</h1>
<h2 class="cc-subtitle">Welcome to CertiChain</h2>
<p class="cc-lead">Verify certificates instantly, with tamper-proof proof on the blockchain.</p>
<div class="cc-chips">
<span class="cc-pill"><span class="cc-dot" style="background:#5AA9D6;"></span>Secure</span>
<span class="cc-pill"><span class="cc-dot" style="background:#FEB602;"></span>Transparent</span>
<span class="cc-pill"><span class="cc-dot" style="background:#FF58AE;"></span>Trustworthy</span>
</div>
</div>
""".replace("__LAYERS__", layer_html), unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])

    with col2:
        if st.button("Let's Go  →", key="welcome_start", use_container_width=True):
            st.session_state.started = True
            st.rerun()

    st.stop()
#-----------------HOME PAGE-----------------
elif page == "Home":
    from urllib.parse import quote

    # PADLOCK NETWORK DRAWING (embedded through CSS, because st.html blocks inline <svg>)
    lock = (
        "<path d='M28 52V34a22 22 0 0 1 44 0V52' fill='none' stroke='#e7f5ed' "
        "stroke-width='10' stroke-linecap='round'/>"
        "<rect x='8' y='50' width='84' height='64' rx='10' fill='#e7f5ed'/>"
        "<circle cx='50' cy='76' r='9' fill='#0b4a3a'/>"
        "<rect x='46' y='78' width='8' height='22' rx='3' fill='#0b4a3a'/>"
    )

    net_svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 560'>
<g stroke='#e7f5ed' stroke-opacity='0.55' stroke-width='1.3' fill='none'>
<line x1='130' y1='70' x2='255' y2='150'/>
<line x1='130' y1='70' x2='500' y2='35'/>
<line x1='130' y1='70' x2='50' y2='300'/>
<line x1='130' y1='70' x2='300' y2='330'/>
<line x1='130' y1='70' x2='440' y2='230'/>
<line x1='870' y1='70' x2='745' y2='150'/>
<line x1='870' y1='70' x2='500' y2='35'/>
<line x1='870' y1='70' x2='950' y2='300'/>
<line x1='870' y1='70' x2='700' y2='330'/>
<line x1='870' y1='70' x2='560' y2='230'/>
<line x1='500' y1='35' x2='255' y2='150'/>
<line x1='500' y1='35' x2='745' y2='150'/>
<line x1='500' y1='35' x2='500' y2='174'/>
<line x1='255' y1='150' x2='440' y2='250'/>
<line x1='745' y1='150' x2='560' y2='250'/>
<line x1='300' y1='330' x2='440' y2='290'/>
<line x1='700' y1='330' x2='560' y2='290'/>
<line x1='255' y1='150' x2='300' y2='330'/>
<line x1='745' y1='150' x2='700' y2='330'/>
<line x1='50' y1='300' x2='300' y2='330'/>
<line x1='950' y1='300' x2='700' y2='330'/>
<line x1='300' y1='330' x2='170' y2='470'/>
<line x1='700' y1='330' x2='830' y2='470'/>
<line x1='50' y1='300' x2='170' y2='470'/>
<line x1='950' y1='300' x2='830' y2='470'/>
</g>
<g fill='#e7f5ed'>
<circle cx='130' cy='70' r='3.5'/>
<circle cx='870' cy='70' r='3.5'/>
<circle cx='500' cy='35' r='3.5'/>
<circle cx='50' cy='300' r='3.5'/>
<circle cx='950' cy='300' r='3.5'/>
<circle cx='170' cy='470' r='3.5'/>
<circle cx='830' cy='470' r='3.5'/>
</g>
<g transform='translate(425,160) scale(1.5)'>{lock}</g>
<g transform='translate(230,120) scale(0.5)'>{lock}</g>
<g transform='translate(720,120) scale(0.5)'>{lock}</g>
<g transform='translate(277,302) scale(0.46)'>{lock}</g>
<g transform='translate(677,302) scale(0.46)'>{lock}</g>
</svg>"""

    net_uri = "data:image/svg+xml;utf8," + quote(net_svg)

    # HOMEPAGE CSS - FULL SCREEN BANNER (NO BORDER), GREEN COLORS
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;800&display=swap');

    .stApp,
    [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 15% 15%, #064b3b 0%, transparent 35%),
        radial-gradient(circle at 85% 80%, #075b42 0%, transparent 35%),
        linear-gradient(135deg, #020b12, #031b1a 55%, #002d25) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* ===== MENU / TOP-BAR BUTTONS: WHITE (Deploy, three dots, sidebar arrows) ===== */
html body .stApp [data-testid="stHeader"] *,
html body .stApp [data-testid="stToolbar"] *,
html body .stApp [data-testid="stMainMenu"] *,
html body .stApp [data-testid="stAppDeployButton"] *,
html body .stApp [data-testid="stSidebarCollapseButton"] *,
html body .stApp [data-testid="stExpandSidebarButton"] *,
html body .stApp [data-testid="stSidebarCollapsedControl"] * {
    color: #ffffff !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stHeader"] svg,
html body .stApp [data-testid="stToolbar"] svg,
html body .stApp [data-testid="stMainMenu"] svg,
html body .stApp [data-testid="stAppDeployButton"] svg,
html body .stApp [data-testid="stSidebarCollapseButton"] svg,
html body .stApp [data-testid="stExpandSidebarButton"] svg,
html body .stApp [data-testid="stSidebarCollapsedControl"] svg {
    fill: #ffffff !important;
}

.main .block-container,
[data-testid="stMainBlockContainer"] {
    background: transparent !important;
    padding: 0 !important;
    max-width: 100% !important;
}

[data-testid="stVerticalBlock"] {
    gap: 0 !important;
}

[data-testid="stSidebar"] {
    background: #061b17 !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.cc-banner {
    position: relative;
    width: 100%;
    height: 100vh;
    min-height: 520px;
    overflow: hidden;
    background:
        radial-gradient(circle at 78% 45%, #0a8f6a55 0%, transparent 42%),
        radial-gradient(circle at 12% 18%, #0b6b5255 0%, transparent 38%);
}

.cc-keys {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 45%;
    background:
        repeating-linear-gradient(90deg, #36e6a0 0 40px, transparent 40px 50px),
        repeating-linear-gradient(0deg, transparent 0 34px, #061a20 34px 44px);
    opacity: 0.12;
    -webkit-mask-image: linear-gradient(to top, #000, transparent);
    mask-image: linear-gradient(to top, #000, transparent);
}

.cc-binary {
    position: absolute;
    right: 12%;
    top: 36%;
    color: rgba(231, 245, 237, 0.16);
    font-size: clamp(30px, 3.2vw, 56px);
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: 3px;
}

.cc-binary-l {
    position: absolute;
    left: 12%;
    top: 36%;
    color: rgba(231, 245, 237, 0.16);
    font-size: clamp(30px, 3.2vw, 56px);
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: 3px;
}

.cc-net {
    position: absolute;
    inset: 0;
    background-image: url("__NET__");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
}

.cc-brand {
    position: absolute;
    top: 72px;
    right: 48px;
    background: #0a3e33;
    border: 1px solid #17634c;
    color: #36e6a0 !important;
    padding: 6px 20px;
    border-radius: 16px;
    font-family: 'Poppins', 'Segoe UI', sans-serif;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.5px;
}

/* STYLISH CAPTION */
.cc-caption {
    position: absolute;
    left: 50%;
    bottom: 118px;
    transform: translateX(-50%);
    width: max-content;
    max-width: 86%;
    text-align: center;
}

.cc-cap1 {
    display: block;
    color: #e7f5ed !important;
    font-family: 'Poppins', 'Segoe UI', sans-serif;
    font-size: clamp(11px, 1.05vw, 16px);
    font-weight: 600;
    letter-spacing: 0.38em;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.cc-cap2 {
    display: block;
    font-family: 'Poppins', 'Segoe UI', sans-serif;
    font-size: clamp(20px, 2.6vw, 40px);
    font-weight: 800;
    line-height: 1.15;
    background: linear-gradient(90deg, #43e6a4, #d9ffee 50%, #36e6a0);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    color: transparent !important;
    filter: drop-shadow(0 0 14px rgba(54, 230, 160, 0.45));
}

.cc-cap-line {
    width: 110px;
    height: 3px;
    border-radius: 3px;
    margin: 12px auto 0;
    background: linear-gradient(90deg, transparent, #36e6a0, transparent);
}

/* ===== VERIFY BUTTON: BOTTOM RIGHT, SAME COLOURS AS THE HOME PAGE ===== */
html body .stApp .st-key-hv_btn {
    position: fixed !important;
    right: 40px;
    bottom: 32px;
    z-index: 1000;
    width: auto !important;
}

html body .stApp.stApp.stApp .st-key-hv_btn button {
    background: linear-gradient(135deg, #0b5a45, #0a3e33) !important;
    border: 1px solid #36e6a0 !important;
    border-radius: 9999px !important;
    padding: 16px 32px !important;
    min-height: 56px;
    box-shadow: 0 10px 30px rgba(10, 62, 51, 0.7), 0 0 0 4px rgba(54, 230, 160, 0.10) !important;
    transition: background .15s cubic-bezier(0.4, 0, 0.2, 1), transform .15s cubic-bezier(0.4, 0, 0.2, 1);
}

html body .stApp.stApp.stApp .st-key-hv_btn button,
html body .stApp.stApp.stApp .st-key-hv_btn button * {
    color: #36e6a0 !important;
    -webkit-text-fill-color: #36e6a0 !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    font-family: 'Poppins', 'Segoe UI', sans-serif !important;
}

html body .stApp.stApp.stApp .st-key-hv_btn button:hover {
    background: linear-gradient(135deg, #0f6b52, #0b4a3b) !important;
    transform: translateY(-2px);
}

html body .stApp.stApp.stApp .st-key-hv_btn button:hover,
html body .stApp.stApp.stApp .st-key-hv_btn button:hover * {
    color: #d9ffee !important;
    -webkit-text-fill-color: #d9ffee !important;
}

html body .stApp.stApp.stApp .st-key-hv_btn button:active {
    background: #08362c !important;
    transform: none;
}

html body .stApp.stApp.stApp .st-key-hv_btn button:focus-visible {
    outline: 3px solid #5AA9D6 !important;
    outline-offset: 3px !important;
}

html body .stApp.stApp.stApp .st-key-hv_btn button:disabled {
    background: #2b3a36 !important;
    border-color: #4a5a55 !important;
    box-shadow: none !important;
    cursor: not-allowed;
}

/* ===== VERIFY POP-UP: my own modal, so it always uses the Home colours ===== */
html body .stApp.stApp.stApp .st-key-hv_modal {
    position: fixed !important;
    inset: 0;
    z-index: 2000;
    width: 100vw !important;
    height: 100vh !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    background: rgba(0, 8, 6, 0.74) !important;
    backdrop-filter: blur(5px);
    -webkit-backdrop-filter: blur(5px);
}
html body .stApp.stApp.stApp .st-key-hv_modal > * {
    width: min(580px, 92vw) !important;
    max-width: 92vw !important;
}
html body .stApp.stApp.stApp .st-key-hv_card {
    position: relative;
    display: flex !important;
    flex-direction: column !important;
    gap: 10px !important;
    max-height: 88vh;
    overflow-y: auto;
    padding: 28px !important;
    background: #04201b !important;
    border: 1px solid #17634c !important;
    border-radius: 22px !important;
    box-shadow: 0 30px 80px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(54, 230, 160, 0.10) !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stVerticalBlock"] { gap: 10px !important; }
html body .stApp.stApp.stApp .st-key-hv_card, html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stMarkdownContainer"],
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stMarkdownContainer"] *,
html body .stApp.stApp.stApp .st-key-hv_card label, html body .stApp.stApp.stApp .st-key-hv_card label * {
    color: #e7f5ed !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stMarkdownContainer"] strong { color: #ffffff !important; font-weight: 700; }
html body .stApp.stApp.stApp .st-key-hv_card .hv-mhead {
    color: #ffffff !important; font-family: 'Poppins', 'Segoe UI', sans-serif;
    font-size: 26px; font-weight: 800; letter-spacing: -0.3px; padding-right: 48px;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stForm"] {
    background: transparent !important; border: 0 !important; padding: 0 !important;
}

/* text box */
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stTextInput"] * {
    background: transparent !important;
    background-image: none !important;
    box-shadow: none !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stTextInput"] div:has(> input) {
    background: #0b1a21 !important;
    border: 0 !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stTextInput"] [data-testid="stTextInputRootElement"] {
    background: #0b1a21 !important;
    border: 1px solid rgba(54, 230, 160, 0.45) !important;
    border-radius: 12px !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #36e6a0 !important;
    box-shadow: 0 0 0 2px rgba(54, 230, 160, 0.5) !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stTextInput"] input {
    background: #0b1a21 !important;
    background-color: #0b1a21 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 16px !important;
    letter-spacing: 0.4px;
    padding-top: 14px !important;
    padding-bottom: 14px !important;
}
html body .stApp.stApp.stApp .st-key-hv_card input:-webkit-autofill,
html body .stApp.stApp.stApp .st-key-hv_card input:-webkit-autofill:hover,
html body .stApp.stApp.stApp .st-key-hv_card input:-webkit-autofill:focus,
html body .stApp.stApp.stApp .st-key-hv_card input:-webkit-autofill:active {
    -webkit-box-shadow: 0 0 0 1000px #0b1a21 inset !important;
    box-shadow: 0 0 0 1000px #0b1a21 inset !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border-radius: 12px !important;
    transition: background-color 9999s ease-in-out 0s;
}
html body .stApp.stApp.stApp .st-key-hv_card input::placeholder {
    color: #8fb8ab !important; -webkit-text-fill-color: #8fb8ab !important; opacity: 1 !important;
}

/* Verify (submit) button */
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stFormSubmitButton"] > button {
    background: #36e6a0 !important;
    border: 1px solid #36e6a0 !important;
    border-radius: 9999px !important;
    padding: 12px 24px !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stFormSubmitButton"] > button,
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stFormSubmitButton"] > button * {
    color: #031b1a !important; -webkit-text-fill-color: #031b1a !important; font-weight: 800 !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stFormSubmitButton"] > button:hover {
    background: #7df2cc !important; border-color: #7df2cc !important;
}

/* close button (top right of the card) */
html body .stApp.stApp.stApp .st-key-hv_close { position: absolute !important; top: 16px; right: 16px; width: auto !important; z-index: 3; }
html body .stApp.stApp.stApp .st-key-hv_close button {
    background: transparent !important;
    border: 1px solid rgba(54, 230, 160, 0.55) !important;
    border-radius: 9999px !important;
    min-height: 38px; width: 38px; padding: 0 !important;
}
html body .stApp.stApp.stApp .st-key-hv_close button, html body .stApp.stApp.stApp .st-key-hv_close button * {
    color: #36e6a0 !important; -webkit-text-fill-color: #36e6a0 !important; font-weight: 800 !important;
}
html body .stApp.stApp.stApp .st-key-hv_close button:hover { background: rgba(54, 230, 160, 0.16) !important; }
html body .stApp.stApp.stApp .st-key-hv_close button:focus-visible { outline: 2px solid #5AA9D6 !important; outline-offset: 2px !important; }

/* results */
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stAlert"] {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 1px solid rgba(54, 230, 160, 0.35) !important;
    border-radius: 12px !important;
}
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stAlert"] * { background: transparent !important; color: #ffffff !important; }
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stCode"] { border: 1px solid rgba(54, 230, 160, 0.25) !important; border-radius: 10px !important; }
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stCode"],
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stCode"] pre,
html body .stApp.stApp.stApp .st-key-hv_card [data-testid="stCode"] code {
    background: rgba(0, 3, 13, 0.7) !important;
    color: #e7f5ed !important;
    white-space: pre-wrap !important;
    word-break: break-all !important;
}

@media (max-width: 700px) {
    .cc-binary, .cc-binary-l {
        display: none;
    }

    .cc-caption {
        max-width: 90%;
        padding: 0 16px;
    }

    html body .stApp .st-key-hv_btn {
        right: 16px;
        bottom: 16px;
    }
}
</style>
"""
    st.html(css.replace("__NET__", net_uri))

    st.html(animation_css() + animation_html())

    # FULL SCREEN BANNER
    

    # VERIFY POP-UP: asks for the Certificate ID and verifies it right here
    def open_verify():
        st.session_state.hv_open = True

    def close_verify():
        st.session_state.hv_open = False

    if st.session_state.get("hv_open"):
        with st.container(key="hv_modal"):
            with st.container(key="hv_card"):
                st.markdown('<div class="hv-mhead">Verify Certificate</div>', unsafe_allow_html=True)
                st.button("\u2715", key="hv_close", on_click=close_verify)

                st.write("Enter the Certificate ID to check it against the blockchain.")

                with st.form("hv_form"):
                    certificate_id = st.text_input(
                        "Certificate ID",
                        placeholder="Example: CERT-1001",
                        key="hv_cert_id",
                        autocomplete="off",
                    )
                    submitted = st.form_submit_button("Verify", use_container_width=True)

                if submitted:
                    certificate_id = certificate_id.strip().upper()

                    if not certificate_id:
                        st.warning("Please enter a Certificate ID.")

                    else:
                        certificate = database.get_certificate(certificate_id)

                        if certificate:
                            certificate_data = {
                                "certificate_id": certificate["certificate_id"],
                                "student_name": certificate["student_name"],
                                "institution": certificate["institution"],
                                "course": certificate["course"],
                                "certificate_type": certificate["certificate_type"],
                                "issue_date": certificate["issue_date"]
                            }

                            current_hash = generate_hash(certificate_data)

                            if (
                                current_hash == certificate["certificate_hash"]
                                and blockchain.verify_certificate(certificate_id, current_hash)
                            ):
                                st.success("Certificate is VALID.")

                                st.write("**Student Name:**", certificate["student_name"])
                                st.write("**Institution:**", certificate["institution"])
                                st.write("**Course:**", certificate["course"])
                                st.write("**Certificate Type:**", certificate["certificate_type"])
                                st.write("**Issue Date:**", certificate["issue_date"])

                                st.write("**Certificate Hash:**")
                                st.code(certificate["certificate_hash"])

                            else:
                                st.error("Certificate verification failed. The certificate data may have changed.")

                        else:
                            st.error("Certificate ID not found.")

    # VERIFY BUTTON (bottom right) - opens the pop-up above
    st.button("Verify Certificate  \u2192", key="hv_btn", on_click=open_verify)

# ---------------- ADMIN DASHBOARD ----------------
elif page == "Admin Dashboard":

    from urllib.parse import quote

# =====================================================================
#  ADMIN DASHBOARD - 3D BACKGROUND (only change; design + colours stay the same)
#  Inside  elif page == "Admin Dashboard":  make TWO edits. Nothing else in the page changes.
# =====================================================================
#
#  EDIT 1 (replace):  delete the whole artwork section that starts with the comment
#      "# Background artwork (same glowing data lines + dotted wave + orbs"
#  and ends with the line   bg_svg = "data:image/svg+xml," + quote("".join(svg_parts), safe="")
#  (that is: ref_dots, svg_parts, the 3 for-loops, svg_parts.append('</svg>') and bg_svg).
#  In its place paste everything between START and END below.
#  Keep the line  "from urllib.parse import quote"  that is above it.
#
#  EDIT 2 (add one line):  directly under
#      st.markdown(page_css, unsafe_allow_html=True)
#  add
#      st.markdown(bg3d_markup, unsafe_allow_html=True)
#  (it must come before:  # ---------------- Dashboard (logic unchanged) ----------------)
#
# >>> START OF EDIT 1 (indented 4 spaces, as inside the elif block)
    # ------------------------------------------------------------------
    # 3D BACKGROUND (replaces the old static artwork section).
    # Same artwork as before - glowing data lines + dotted wave + orbs -
    # split into depth layers that move slowly. Colours/design unchanged.
    # ------------------------------------------------------------------
    ref_dots = [
        (217, 222), (238, 196), (246, 220), (235, 247), (266, 123),
        (307, 313), (299, 347), (311, 343), (327, 336), (319, 370), (331, 366),
        (438, 168), (447, 193), (426, 297), (442, 318), (462, 359),
        (541, 188), (525, 329), (533, 366),
        (621, 88), (630, 116), (638, 196), (646, 225), (607, 247),
        (728, 339), (742, 348), (752, 323),
        (813, 180), (831, 147), (823, 205), (846, 208), (861, 231), (851, 256),
        (902, 146), (959, 250), (971, 222), (981, 299), (994, 266), (951, 293),
    ]

    svg_head = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" '
        'viewBox="0 0 1000 600">'
        '<defs>'
        '<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="0" y2="460">'
        '<stop offset="0" stop-color="#19E6A1" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</linearGradient>'
        '<radialGradient id="g">'
        '<stop offset="0" stop-color="#7DFFD0" stop-opacity="0.95"/>'
        '<stop offset="0.35" stop-color="#19E6A1" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
    )

    def make_svg(parts):
        return "data:image/svg+xml," + quote(svg_head + "".join(parts) + "</svg>", safe="")

    stem_groups = [[], [], [], []]
    for i, (px, py) in enumerate(ref_dots):
        x = (px - 147) / 921 * 1000
        y = (py - 49) / 611 * 600
        op = 0.22 if 250 < x < 750 else 0.8   # dimmer behind the content
        stem_groups[i % 4].append(
            f'<g opacity="{op}">'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="460" '
            f'stroke="url(#l)" stroke-width="1"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2AF5B0"/>'
            f'</g>'
        )

    wave_layers = []
    for opacity, dy in [(0.65, 0), (0.5, 14), (0.38, 28), (0.26, 42)]:
        wave_layers.append([
            f'<path d="M-20 {540 + dy} C 140 {400 + dy}, 300 {380 + dy}, 430 {470 + dy} '
            f'S 600 {560 + dy}, 700 {450 + dy} S 900 {380 + dy}, 1020 {500 + dy}" '
            f'fill="none" stroke="#19E6A1" stroke-opacity="{opacity}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0.1 5"/>'
        ])

    orb_groups = [[], []]
    for j, (cx, cy, r) in enumerate([(40, 490, 30), (150, 560, 34), (430, 500, 28), (505, 575, 40),
                                     (640, 520, 46), (790, 545, 26), (870, 520, 30), (960, 585, 34)]):
        orb_groups[j % 2].append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)"/>')

    # (svg parts, depth z, animation, seconds, delay)
    layer_specs = (
        [(stem_groups[0], -320, "bob", 9.0, 0), (stem_groups[1], -200, "bob", 7.5, -3),
         (stem_groups[2], -90, "bob", 8.5, -5), (stem_groups[3], 40, "bob", 6.5, -2)]
        + [(wave_layers[0], -180, "wave", 7.0, 0), (wave_layers[1], -130, "wave", 7.6, -2),
           (wave_layers[2], -80, "wave", 8.2, -4), (wave_layers[3], -30, "wave", 8.8, -6)]
        + [(orb_groups[0], -110, "pulse", 6.0, 0), (orb_groups[1], 30, "pulse", 7.0, -3)]
    )

    layer_css = ""
    layer_html = ""
    for k, (parts, z, anim, dur, delay) in enumerate(layer_specs):
        s = round((900 - z) / 900 * 1.1, 3)
        layer_css += (
            f'.bg3d-l{k}{{background-image:url("{make_svg(parts)}");--z:{z}px;--s:{s};'
            f'animation:bg3d-{anim} {dur}s ease-in-out {delay}s infinite alternate;}}\n'
        )
        layer_html += f'<div class="bg3d-layer bg3d-l{k}"></div>'

    bg3d_css = """
<style>
[data-testid="stAppViewContainer"] { isolation: isolate; }
[data-testid="stElementContainer"]:has(.bg3d), .element-container:has(.bg3d) {
    position: absolute !important; width: 0 !important; height: 0 !important;
    margin: 0 !important; overflow: visible !important;
}
.bg3d { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none;
        perspective: 900px; perspective-origin: 50% 45%; }
.bg3d-scene { position: absolute; inset: 0; transform-style: preserve-3d;
              animation: bg3d-cam 14s ease-in-out infinite alternate; }
.bg3d-layer { position: absolute; inset: 0; background-position: center bottom; background-size: cover;
              background-repeat: no-repeat; transform-origin: 50% 100%;
              transform: translateZ(var(--z)) scale(var(--s)); }
@keyframes bg3d-cam  { from { transform: rotateY(-3.5deg) rotateX(1deg); } to { transform: rotateY(3.5deg) rotateX(-.8deg); } }
@keyframes bg3d-bob  { from { transform: translateZ(var(--z)) scale(var(--s)) translateY(-1.4vh); }
                       to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(1.6vh); } }
@keyframes bg3d-wave { from { transform: translateZ(var(--z)) scale(var(--s)) translateY(0) scaleY(1); }
                       to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(-2.2vh) scaleY(1.06); } }
@keyframes bg3d-pulse{ from { opacity: .6; transform: translateZ(var(--z)) scale(var(--s)) scale(.94); }
                       to   { opacity: 1;  transform: translateZ(var(--z)) scale(var(--s)) scale(1.09); } }
@media (prefers-reduced-motion: reduce) { .bg3d * { animation: none !important; } }
__LAYER_CSS__
</style>""".replace("__LAYER_CSS__", layer_css.strip())

    bg3d_markup = bg3d_css.strip() + '<div class="bg3d"><div class="bg3d-scene">' + layer_html + '</div></div>'

    # old static image is no longer used (kept as an empty picture so the
    # existing page_css line below still works unchanged)
    bg_svg = "data:image/svg+xml," + quote("<svg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/>", safe="")
# <<< END OF EDIT 1

    # ------------------------------------------------------------------
    # Theme. Text/UI colours come from the Magnific tokens:
    # #FFFFFF #E3E3E3 #C5C5C5 #101010 #5AA9D6, radius 8px / 16px / 9999px,
    # 4px spacing grid.
    # ------------------------------------------------------------------
    page_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap');

    /* ================= full-screen background ================= */
    html, body { background: #00030D !important; }
    html body .stApp {
        background:
            url("__BG_SVG__") center bottom / cover no-repeat,
            radial-gradient(ellipse 65% 45% at 50% 100%, rgba(25, 230, 161, 0.55), rgba(25, 230, 161, 0) 70%),
            linear-gradient(180deg, #00030D 0%, #00111B 60%, #002B25 100%) !important;
        background-attachment: fixed !important;
    }
    html body .stApp [data-testid="stAppViewContainer"],
    html body .stApp [data-testid="stMain"],
    html body .stApp [data-testid="stMainBlockContainer"],
    html body .stApp .main,
    html body .stApp .block-container { background: transparent !important; }
    html body .stApp, html body .stApp button, html body .stApp input, html body .stApp textarea {
        font-family: klarheit, 'Geist', 'Times New Roman', sans-serif !important;
    }

    /* ================= top bar + sidebar ================= */
    html body .stApp [data-testid="stHeader"] { background: transparent !important; }
    html body .stApp [data-testid="stHeader"] *, html body .stApp [data-testid="stToolbar"] * {
        color: #E3E3E3 !important; fill: #E3E3E3 !important;
    }
    html body .stApp [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #00070F 0%, #00141A 55%, #00231D 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.12);
    }
    html body .stApp [data-testid="stSidebar"] > div:first-child,
    html body .stApp [data-testid="stSidebarContent"] { background: transparent !important; }

    /* ================= text ================= */
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"],
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] *,
    html body .stApp.stApp.stApp [data-testid="stWidgetLabel"], html body .stApp.stApp.stApp [data-testid="stWidgetLabel"] *,
    html body .stApp.stApp.stApp label, html body .stApp.stApp.stApp label * { color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] strong { color: #FFFFFF !important; font-weight: 600; }
    html body .stApp.stApp.stApp h1, html body .stApp.stApp.stApp h2, html body .stApp.stApp.stApp h3,
    html body .stApp.stApp.stApp [data-testid="stHeading"], html body .stApp.stApp.stApp [data-testid="stHeading"] *,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h1,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h2,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h3 { color: #FFFFFF !important; font-weight: 600 !important; }
    html body .stApp.stApp.stApp hr { border-color: rgba(255, 255, 255, 0.16) !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] code {
        background: rgba(255, 255, 255, 0.14) !important;
        color: #FFFFFF !important;
        border-radius: 4px !important;
        padding: 2px 6px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCaptionContainer"], html body .stApp.stApp.stApp [data-testid="stCaptionContainer"] * { color: #C5C5C5 !important; }

    /* ================= metric card ================= */
    html body .stApp.stApp.stApp [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: none !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stMetric"] * { background: transparent !important; }
    html body .stApp.stApp.stApp [data-testid="stMetricLabel"], html body .stApp.stApp.stApp [data-testid="stMetricLabel"] * {
        color: #C5C5C5 !important; opacity: 1 !important; font-size: 16px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stMetricValue"], html body .stApp.stApp.stApp [data-testid="stMetricValue"] * {
        color: #FFFFFF !important; opacity: 1 !important;
        font-size: 56px !important; line-height: 64px !important; font-weight: 600 !important;
    }

    /* ================= status messages ================= */
    html body .stApp.stApp.stApp [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        overflow: hidden;
    }
    html body .stApp.stApp.stApp [data-testid="stAlert"] * {
        background: transparent !important; color: #FFFFFF !important; opacity: 1 !important;
    }

    /* ================= expanders (certificate cards) ================= */
    html body .stApp.stApp.stApp [data-testid="stExpander"] details {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] details:hover {
        background: rgba(255, 255, 255, 0.09) !important;
        border-color: rgba(255, 255, 255, 0.32) !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary { padding: 16px 24px !important; border-radius: 16px; }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary, html body .stApp.stApp.stApp [data-testid="stExpander"] summary * {
        color: #FFFFFF !important; fill: #FFFFFF !important; background: transparent !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary:focus-visible { outline: 2px solid #5AA9D6; outline-offset: 2px; }
    html body .stApp.stApp.stApp [data-testid="stExpanderDetails"] { padding: 0 24px 24px 24px !important; }

    /* ================= hash / code boxes ================= */
    html body .stApp.stApp.stApp [data-testid="stCode"] {
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCode"], html body .stApp.stApp.stApp [data-testid="stCode"] pre, html body .stApp.stApp.stApp [data-testid="stCode"] code {
        background: rgba(0, 3, 13, 0.7) !important;
        color: #E3E3E3 !important;
        white-space: pre-wrap !important;
        word-break: break-all !important;
    }

    /* ================= form card ================= */
    html body .stApp.stApp.stApp [data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }

    /* ================= text / password / date / dropdown fields ================= */
    /* 1) everything inside a field widget: transparent, white text */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] *, html body .stApp.stApp.stApp [data-testid="stTextArea"] *,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] *, html body .stApp.stApp.stApp [data-testid="stDateInput"] *,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] *, html body .stApp.stApp.stApp [data-testid="stMultiSelect"] * {
        background: transparent !important;
        background-image: none !important;
        box-shadow: none !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
    }
    /* 2) the boxes around the typed value: solid dark */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stTextArea"] div:has(> textarea),
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stDateInput"] div:has(> input) {
        background: #0B1A21 !important;
        border: 0 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"],
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"],
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"],
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        background: #0B1A21 !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
    }
    /* 3) focus ring */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
        border-color: #5AA9D6 !important;
        box-shadow: 0 0 0 2px #5AA9D6 !important;
    }
    /* 4) icons, placeholder, autofill */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] svg, html body .stApp.stApp.stApp [data-testid="stNumberInput"] svg,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] svg, html body .stApp.stApp.stApp [data-testid="stSelectbox"] svg,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] svg { fill: #E3E3E3 !important; color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp input::placeholder, html body .stApp.stApp.stApp textarea::placeholder {
        color: #AAAAAA !important; -webkit-text-fill-color: #AAAAAA !important; opacity: 1 !important;
    }
    html body .stApp.stApp.stApp input:-webkit-autofill {
        -webkit-box-shadow: 0 0 0 1000px #0B1A21 inset !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

        html body [data-baseweb="popover"] [data-baseweb="menu"],
    html body [data-baseweb="popover"] ul[role="listbox"] {
        background: #00141A !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body [data-baseweb="popover"] li,
    html body [data-baseweb="popover"] li * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
    }
    html body [data-baseweb="popover"] li:hover,
    html body [data-baseweb="popover"] li[aria-selected="true"] {
        background: rgba(255, 255, 255, 0.12) !important;
    }

    /* ================= date picker popup ================= */
    html body [data-baseweb="calendar"], html body [data-baseweb="calendar"] > div {
        background: #00141A !important;
    }
    html body [data-baseweb="calendar"] * { color: #E3E3E3 !important; }
    html body [data-baseweb="calendar"] button,
    html body [data-baseweb="calendar"] div[role="gridcell"] { background: transparent !important; }
    html body [data-baseweb="calendar"] [aria-selected="true"],
    html body [data-baseweb="calendar"] [aria-selected="true"] * {
        background: #5AA9D6 !important; color: #101010 !important;
    }
    

    /* ================= QR image ================= */
    html body .stApp.stApp.stApp [data-testid="stImage"] img { background: #FFFFFF; padding: 16px; border-radius: 16px; }

    /* ================= buttons ================= */
    html body .stApp.stApp.stApp .stButton > button,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button {
        background: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 9999px !important;
        padding: 12px 24px !important;
        font-size: 16px; line-height: 24px; font-weight: 600;
        box-shadow: none !important;
        transition: background-color 0.15s cubic-bezier(0.4, 0, 0.2, 1),
                    border-color 0.15s cubic-bezier(0.4, 0, 0.2, 1);
    }
    html body .stApp.stApp.stApp .stButton > button, html body .stApp.stApp.stApp .stButton > button *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button, html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button, html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button * {
        color: #101010 !important;
        -webkit-text-fill-color: #101010 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:hover,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:hover,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:hover {
        background: #E3E3E3 !important; border-color: #E3E3E3 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:focus-visible {
        outline: 2px solid #5AA9D6 !important; outline-offset: 2px !important;
    }
    html body .stApp.stApp.stApp .stButton > button:active,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:active,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:active {
        background: #C5C5C5 !important; border-color: #C5C5C5 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled {
        background: #737373 !important; border-color: #737373 !important; cursor: not-allowed;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled * {
        color: #E3E3E3 !important; -webkit-text-fill-color: #E3E3E3 !important;
    }
    </style>
    """.replace("__BG_SVG__", bg_svg)

    st.markdown(page_css, unsafe_allow_html=True)
    st.markdown(bg3d_markup, unsafe_allow_html=True)

    # ---------------- Dashboard (logic unchanged) ----------------
    if not st.session_state.admin_logged_in:
        admin_login()
        st.stop()

    st.title("📊 Admin Dashboard")
    st.write("View all registered certificates.")

    total = len(database.get_all_certificates())

    st.metric("Total Certificates", total)
    if blockchain.is_blockchain_connected():
        st.success("🟢 Blockchain Connected")
        st.write("**Blockchain Network ID:**", blockchain.w3.eth.chain_id)
        st.write("**Smart Contract Address:**", blockchain.CONTRACT_ADDRESS)
    else:
        st.error("🔴 Blockchain Disconnected")
    st.markdown("---")

    if total == 0:
        st.info("No certificates registered yet.")

    else:
        certificates = database.get_all_certificates()
        for cert in certificates:

            with st.expander(f"{cert['certificate_id']} - {cert['student_name']}"):

                st.write("**Student Name:**", cert["student_name"])
                st.write("**Institution:**", cert["institution"])
                st.write("**Course:**", cert["course"])
                st.write("**Certificate Type:**", cert["certificate_type"])
                st.write("**Issue Date:**", cert["issue_date"])

                st.write("**Blockchain Transaction Hash:**")

                st.code(cert["transaction_hash"])
                if st.button("Regenerate Certificate PDF", key=f"regen_{cert['certificate_id']}"):
                    from io import BytesIO
                    import qrcode

                    qr_url = f"https://accompanied-geology-screening-gratis.trycloudflare.com/?certificate_id={cert['certificate_id']}"
                    qr = qrcode.make(qr_url)
                    qr_buffer = BytesIO()
                    qr.save(qr_buffer, format="PNG")

                    pdf_certificate = dict(cert)
                    pdf_certificate["hash"] = cert["certificate_hash"]

                    pdf_bytes = generate_certificate_pdf(
                        pdf_certificate,
                        qr_buffer.getvalue(),
                        None
                )
                    from pypdf import PdfReader
                    from io import BytesIO

                    check_pdf = PdfReader(BytesIO(pdf_bytes))
                    st.write("PDF Subject:", check_pdf.metadata.subject)

                    st.download_button(
                        "Download Updated PDF",
                        data=pdf_bytes,
                        file_name=f"{cert['certificate_id']}.pdf",
                        mime="application/pdf",
                        key=f"download_{cert['certificate_id']}"
                    )

# ---------------- REGISTER CERTIFICATE ----------------

elif page == "Register Certificate":

    from urllib.parse import quote

 # =====================================================================
#  REGISTER CERTIFICATE - 3D BACKGROUND (only change; design + colours stay the same)
#  Inside  elif page == "Register Certificate":  make TWO edits. Nothing else in the page changes.
# =====================================================================
#
#  EDIT 1 (replace):  delete the whole artwork section that starts with the comment
#      "# Background artwork (same glowing data lines + dotted wave + orbs"
#  and ends with the line   bg_svg = "data:image/svg+xml," + quote("".join(svg_parts), safe="")
#  (that is: ref_dots, svg_parts, the 3 for-loops, svg_parts.append('</svg>') and bg_svg).
#  In its place paste everything between START and END below.
#  Keep the line  "from urllib.parse import quote"  that is above it.
#
#  EDIT 2 (add one line):  directly under
#      st.markdown(page_css, unsafe_allow_html=True)
#  add
#      st.markdown(bg3d_markup, unsafe_allow_html=True)
#  (it must come before:  # ---------------- Register form (logic unchanged) ----------------)
#
# >>> START OF EDIT 1 (indented 4 spaces, as inside the elif block)
    # ------------------------------------------------------------------
    # 3D BACKGROUND (replaces the old static artwork section).
    # Same artwork as before - glowing data lines + dotted wave + orbs -
    # split into depth layers that move slowly. Colours/design unchanged.
    # ------------------------------------------------------------------
    ref_dots = [
        (217, 222), (238, 196), (246, 220), (235, 247), (266, 123),
        (307, 313), (299, 347), (311, 343), (327, 336), (319, 370), (331, 366),
        (438, 168), (447, 193), (426, 297), (442, 318), (462, 359),
        (541, 188), (525, 329), (533, 366),
        (621, 88), (630, 116), (638, 196), (646, 225), (607, 247),
        (728, 339), (742, 348), (752, 323),
        (813, 180), (831, 147), (823, 205), (846, 208), (861, 231), (851, 256),
        (902, 146), (959, 250), (971, 222), (981, 299), (994, 266), (951, 293),
    ]

    svg_head = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" '
        'viewBox="0 0 1000 600">'
        '<defs>'
        '<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="0" y2="460">'
        '<stop offset="0" stop-color="#19E6A1" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</linearGradient>'
        '<radialGradient id="g">'
        '<stop offset="0" stop-color="#7DFFD0" stop-opacity="0.95"/>'
        '<stop offset="0.35" stop-color="#19E6A1" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
    )

    def make_svg(parts):
        return "data:image/svg+xml," + quote(svg_head + "".join(parts) + "</svg>", safe="")

    stem_groups = [[], [], [], []]
    for i, (px, py) in enumerate(ref_dots):
        x = (px - 147) / 921 * 1000
        y = (py - 49) / 611 * 600
        op = 0.22 if 250 < x < 750 else 0.8   # dimmer behind the content
        stem_groups[i % 4].append(
            f'<g opacity="{op}">'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="460" '
            f'stroke="url(#l)" stroke-width="1"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2AF5B0"/>'
            f'</g>'
        )

    wave_layers = []
    for opacity, dy in [(0.65, 0), (0.5, 14), (0.38, 28), (0.26, 42)]:
        wave_layers.append([
            f'<path d="M-20 {540 + dy} C 140 {400 + dy}, 300 {380 + dy}, 430 {470 + dy} '
            f'S 600 {560 + dy}, 700 {450 + dy} S 900 {380 + dy}, 1020 {500 + dy}" '
            f'fill="none" stroke="#19E6A1" stroke-opacity="{opacity}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0.1 5"/>'
        ])

    orb_groups = [[], []]
    for j, (cx, cy, r) in enumerate([(40, 490, 30), (150, 560, 34), (430, 500, 28), (505, 575, 40),
                                     (640, 520, 46), (790, 545, 26), (870, 520, 30), (960, 585, 34)]):
        orb_groups[j % 2].append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)"/>')

    # (svg parts, depth z, animation, seconds, delay)
    layer_specs = (
        [(stem_groups[0], -320, "bob", 9.0, 0), (stem_groups[1], -200, "bob", 7.5, -3),
         (stem_groups[2], -90, "bob", 8.5, -5), (stem_groups[3], 40, "bob", 6.5, -2)]
        + [(wave_layers[0], -180, "wave", 7.0, 0), (wave_layers[1], -130, "wave", 7.6, -2),
           (wave_layers[2], -80, "wave", 8.2, -4), (wave_layers[3], -30, "wave", 8.8, -6)]
        + [(orb_groups[0], -110, "pulse", 6.0, 0), (orb_groups[1], 30, "pulse", 7.0, -3)]
    )

    layer_css = ""
    layer_html = ""
    for k, (parts, z, anim, dur, delay) in enumerate(layer_specs):
        s = round((900 - z) / 900 * 1.1, 3)
        layer_css += (
            f'.bg3d-l{k}{{background-image:url("{make_svg(parts)}");--z:{z}px;--s:{s};'
            f'animation:bg3d-{anim} {dur}s ease-in-out {delay}s infinite alternate;}}\n'
        )
        layer_html += f'<div class="bg3d-layer bg3d-l{k}"></div>'

    bg3d_css = """
<style>
[data-testid="stAppViewContainer"] { isolation: isolate; }
[data-testid="stElementContainer"]:has(.bg3d), .element-container:has(.bg3d) {
    position: absolute !important; width: 0 !important; height: 0 !important;
    margin: 0 !important; overflow: visible !important;
}
.bg3d { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none;
        perspective: 900px; perspective-origin: 50% 45%; }
.bg3d-scene { position: absolute; inset: 0; transform-style: preserve-3d;
              animation: bg3d-cam 14s ease-in-out infinite alternate; }
.bg3d-layer { position: absolute; inset: 0; background-position: center bottom; background-size: cover;
              background-repeat: no-repeat; transform-origin: 50% 100%;
              transform: translateZ(var(--z)) scale(var(--s)); }
@keyframes bg3d-cam  { from { transform: rotateY(-3.5deg) rotateX(1deg); } to { transform: rotateY(3.5deg) rotateX(-.8deg); } }
@keyframes bg3d-bob  { from { transform: translateZ(var(--z)) scale(var(--s)) translateY(-1.4vh); }
                       to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(1.6vh); } }
@keyframes bg3d-wave { from { transform: translateZ(var(--z)) scale(var(--s)) translateY(0) scaleY(1); }
                       to   { transform: translateZ(var(--z)) scale(var(--s)) translateY(-2.2vh) scaleY(1.06); } }
@keyframes bg3d-pulse{ from { opacity: .6; transform: translateZ(var(--z)) scale(var(--s)) scale(.94); }
                       to   { opacity: 1;  transform: translateZ(var(--z)) scale(var(--s)) scale(1.09); } }
@media (prefers-reduced-motion: reduce) { .bg3d * { animation: none !important; } }
__LAYER_CSS__
</style>""".replace("__LAYER_CSS__", layer_css.strip())

    bg3d_markup = bg3d_css.strip() + '<div class="bg3d"><div class="bg3d-scene">' + layer_html + '</div></div>'

    # old static image is no longer used (kept as an empty picture so the
    # existing page_css line below still works unchanged)
    bg_svg = "data:image/svg+xml," + quote("<svg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/>", safe="")
# <<< END OF EDIT 1

    # ------------------------------------------------------------------
    # Theme. Text/UI colours come from the Magnific tokens:
    # #FFFFFF #E3E3E3 #C5C5C5 #101010 #5AA9D6, radius 8px / 16px / 9999px,
    # 4px spacing grid.
    # ------------------------------------------------------------------
    page_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap');

    /* ================= full-screen background ================= */
    html, body { background: #00030D !important; }
    html body .stApp {
        background:
            url("__BG_SVG__") center bottom / cover no-repeat,
            radial-gradient(ellipse 65% 45% at 50% 100%, rgba(25, 230, 161, 0.55), rgba(25, 230, 161, 0) 70%),
            linear-gradient(180deg, #00030D 0%, #00111B 60%, #002B25 100%) !important;
        background-attachment: fixed !important;
    }
    html body .stApp [data-testid="stAppViewContainer"],
    html body .stApp [data-testid="stMain"],
    html body .stApp [data-testid="stMainBlockContainer"],
    html body .stApp .main,
    html body .stApp .block-container { background: transparent !important; }
    html body .stApp, html body .stApp button, html body .stApp input, html body .stApp textarea {
        font-family: klarheit, 'Geist', 'Times New Roman', sans-serif !important;
    }

    /* ================= top bar + sidebar ================= */
    html body .stApp [data-testid="stHeader"] { background: transparent !important; }
    html body .stApp [data-testid="stHeader"] *, html body .stApp [data-testid="stToolbar"] * {
        color: #E3E3E3 !important; fill: #E3E3E3 !important;
    }
    html body .stApp [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #00070F 0%, #00141A 55%, #00231D 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.12);
    }
    html body .stApp [data-testid="stSidebar"] > div:first-child,
    html body .stApp [data-testid="stSidebarContent"] { background: transparent !important; }

    /* ================= text ================= */
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"],
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] *,
    html body .stApp.stApp.stApp [data-testid="stWidgetLabel"], html body .stApp.stApp.stApp [data-testid="stWidgetLabel"] *,
    html body .stApp.stApp.stApp label, html body .stApp.stApp.stApp label * { color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] strong { color: #FFFFFF !important; font-weight: 600; }
    html body .stApp.stApp.stApp h1, html body .stApp.stApp.stApp h2, html body .stApp.stApp.stApp h3,
    html body .stApp.stApp.stApp [data-testid="stHeading"], html body .stApp.stApp.stApp [data-testid="stHeading"] *,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h1,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h2,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h3 { color: #FFFFFF !important; font-weight: 600 !important; }
    html body .stApp.stApp.stApp hr { border-color: rgba(255, 255, 255, 0.16) !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] code {
        background: rgba(255, 255, 255, 0.14) !important;
        color: #FFFFFF !important;
        border-radius: 4px !important;
        padding: 2px 6px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCaptionContainer"], html body .stApp.stApp.stApp [data-testid="stCaptionContainer"] * { color: #C5C5C5 !important; }

    /* ================= metric card ================= */
    html body .stApp.stApp.stApp [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: none !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stMetric"] * { background: transparent !important; }
    html body .stApp.stApp.stApp [data-testid="stMetricLabel"], html body .stApp.stApp.stApp [data-testid="stMetricLabel"] * {
        color: #C5C5C5 !important; opacity: 1 !important; font-size: 16px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stMetricValue"], html body .stApp.stApp.stApp [data-testid="stMetricValue"] * {
        color: #FFFFFF !important; opacity: 1 !important;
        font-size: 56px !important; line-height: 64px !important; font-weight: 600 !important;
    }

    /* ================= status messages ================= */
    html body .stApp.stApp.stApp [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        overflow: hidden;
    }
    html body .stApp.stApp.stApp [data-testid="stAlert"] * {
        background: transparent !important; color: #FFFFFF !important; opacity: 1 !important;
    }

    /* ================= expanders (certificate cards) ================= */
    html body .stApp.stApp.stApp [data-testid="stExpander"] details {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] details:hover {
        background: rgba(255, 255, 255, 0.09) !important;
        border-color: rgba(255, 255, 255, 0.32) !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary { padding: 16px 24px !important; border-radius: 16px; }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary, html body .stApp.stApp.stApp [data-testid="stExpander"] summary * {
        color: #FFFFFF !important; fill: #FFFFFF !important; background: transparent !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary:focus-visible { outline: 2px solid #5AA9D6; outline-offset: 2px; }
    html body .stApp.stApp.stApp [data-testid="stExpanderDetails"] { padding: 0 24px 24px 24px !important; }

    /* ================= hash / code boxes ================= */
    html body .stApp.stApp.stApp [data-testid="stCode"] {
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCode"], html body .stApp.stApp.stApp [data-testid="stCode"] pre, html body .stApp.stApp.stApp [data-testid="stCode"] code {
        background: rgba(0, 3, 13, 0.7) !important;
        color: #E3E3E3 !important;
        white-space: pre-wrap !important;
        word-break: break-all !important;
    }

    /* ================= form card ================= */
    html body .stApp.stApp.stApp .st-key-reg_card {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp .st-key-reg_card [data-testid="stForm"] {
        background: transparent !important;
        border: 0 !important;
        border-radius: 0 !important;
        padding: 0 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
    }

    /* ================= text / password / date / dropdown fields ================= */
    /* 1) everything inside a field widget: transparent, white text */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] *, html body .stApp.stApp.stApp [data-testid="stTextArea"] *,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] *, html body .stApp.stApp.stApp [data-testid="stDateInput"] *,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] *, html body .stApp.stApp.stApp [data-testid="stMultiSelect"] * {
        background: transparent !important;
        background-image: none !important;
        box-shadow: none !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
    }
    /* 2) the boxes around the typed value: solid dark */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stTextArea"] div:has(> textarea),
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stDateInput"] div:has(> input) {
        background: #0B1A21 !important;
        border: 0 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"],
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"],
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"],
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        background: #0B1A21 !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
    }
    /* 3) focus ring */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
        border-color: #5AA9D6 !important;
        box-shadow: 0 0 0 2px #5AA9D6 !important;
    }
    /* 4) icons, placeholder, autofill */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] svg, html body .stApp.stApp.stApp [data-testid="stNumberInput"] svg,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] svg, html body .stApp.stApp.stApp [data-testid="stSelectbox"] svg,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] svg { fill: #E3E3E3 !important; color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp input::placeholder, html body .stApp.stApp.stApp textarea::placeholder {
        color: #AAAAAA !important; -webkit-text-fill-color: #AAAAAA !important; opacity: 1 !important;
    }
    html body .stApp.stApp.stApp input:-webkit-autofill {
        -webkit-box-shadow: 0 0 0 1000px #0B1A21 inset !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* ===== Certificate Type + Issue Date boxes: clear dark box with a visible border ===== */
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:last-child,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:last-child,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] > div:last-child {
        background: #0B1A21 !important;
        border: 1px solid rgba(255, 255, 255, 0.34) !important;
        border-radius: 8px !important;
        min-height: 48px;
        box-sizing: border-box;
    }
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:last-child [data-baseweb="select"] > div,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:last-child [data-baseweb="select"] > div,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] > div:last-child [data-baseweb="input"],
    html body .stApp.stApp.stApp [data-testid="stDateInput"] > div:last-child div:has(> input) {
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
    }
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:last-child:focus-within,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:last-child:focus-within,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] > div:last-child:focus-within {
        border-color: #5AA9D6 !important;
        box-shadow: 0 0 0 2px #5AA9D6 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:last-child:hover,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] > div:last-child:hover {
        border-color: rgba(255, 255, 255, 0.6) !important;
    }

    /* ===== POP-UPS: dropdown list + calendar -> dark box, light text (box only) ===== */
    /* text first */
    html body div:has(> [role="option"]) *,
    html body div:has(> div > [role="option"]) *,
    html body div:has(> div > div > [role="option"]) *,
    html body div:has(> div > div > div > [role="option"]) *,
    html body div:has(> div > div > div > div > [role="option"]) *,
    html body ul:has(> [role="option"]) *,
    html body [role="listbox"] *,
    html body div:has(> [role="grid"]) *,
    html body div:has(> div > [role="grid"]) *,
    html body div:has(> div > div > [role="grid"]) *,
    html body div:has(> div > div > div > [role="grid"]) *,
    html body div:has(> div > div > div > div > [role="grid"]) * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
        border-color: transparent;
    }
    /* the boxes themselves */
    html:root:root body div:has(> [role="option"]),
    html:root:root body div:has(> div > [role="option"]),
    html:root:root body div:has(> div > div > [role="option"]),
    html:root:root body div:has(> div > div > div > [role="option"]),
    html:root:root body div:has(> div > div > div > div > [role="option"]),
    html:root:root body ul:has(> [role="option"]),
    html:root:root body [role="listbox"],
    html:root:root body div:has(> [role="grid"]),
    html:root:root body div:has(> div > [role="grid"]),
    html:root:root body div:has(> div > div > [role="grid"]),
    html:root:root body div:has(> div > div > div > [role="grid"]),
    html:root:root body div:has(> div > div > div > div > [role="grid"]) {
        background: #00141A !important;
        background-color: #00141A !important;
        border-radius: 8px !important;
    }
    html body [role="listbox"] {
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
    }
    /* hover / selected option */
    html body [role="option"]:hover,
    html body [role="option"][aria-selected="true"] {
        background: rgba(255, 255, 255, 0.16) !important;
    }
    /* calendar: selected day, disabled (future) days, arrows */
    html body [role="grid"] [aria-selected="true"],
    html body [role="grid"] [aria-selected="true"] * {
        background: #5AA9D6 !important;
        color: #101010 !important;
        -webkit-text-fill-color: #101010 !important;
        border-radius: 8px !important;
    }
    html body [role="grid"] [aria-disabled="true"],
    html body [role="grid"] [aria-disabled="true"] * {
        color: #5E7C75 !important;
        -webkit-text-fill-color: #5E7C75 !important;
    }
    html body [role="grid"] [role="gridcell"]:hover {
        background: rgba(255, 255, 255, 0.14) !important;
        border-radius: 8px !important;
    }

        html body [data-baseweb="popover"] [data-baseweb="menu"],
    html body [data-baseweb="popover"] ul[role="listbox"] {
        background: #00141A !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body [data-baseweb="popover"] li,
    html body [data-baseweb="popover"] li * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
    }
    html body [data-baseweb="popover"] li:hover,
    html body [data-baseweb="popover"] li[aria-selected="true"] {
        background: rgba(255, 255, 255, 0.12) !important;
    }

    /* ================= date picker popup ================= */
    html body [data-baseweb="calendar"], html body [data-baseweb="calendar"] > div {
        background: #00141A !important;
    }
    html body [data-baseweb="calendar"] * { color: #E3E3E3 !important; }
    html body [data-baseweb="calendar"] button,
    html body [data-baseweb="calendar"] div[role="gridcell"] { background: transparent !important; }
    html body [data-baseweb="calendar"] [aria-selected="true"],
    html body [data-baseweb="calendar"] [aria-selected="true"] * {
        background: #5AA9D6 !important; color: #101010 !important;
    }

    /* ================= QR image ================= */
    html body .stApp.stApp.stApp [data-testid="stImage"] img { background: #FFFFFF; padding: 16px; border-radius: 16px; }

    /* ================= buttons ================= */
    html body .stApp.stApp.stApp .stButton > button,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button {
        background: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 9999px !important;
        padding: 12px 24px !important;
        font-size: 16px; line-height: 24px; font-weight: 600;
        box-shadow: none !important;
        transition: background-color 0.15s cubic-bezier(0.4, 0, 0.2, 1),
                    border-color 0.15s cubic-bezier(0.4, 0, 0.2, 1);
    }
    html body .stApp.stApp.stApp .stButton > button, html body .stApp.stApp.stApp .stButton > button *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button, html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button, html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button * {
        color: #101010 !important;
        -webkit-text-fill-color: #101010 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:hover,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:hover,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:hover {
        background: #E3E3E3 !important; border-color: #E3E3E3 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:focus-visible {
        outline: 2px solid #5AA9D6 !important; outline-offset: 2px !important;
    }
    html body .stApp.stApp.stApp .stButton > button:active,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:active,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:active {
        background: #C5C5C5 !important; border-color: #C5C5C5 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled {
        background: #737373 !important; border-color: #737373 !important; cursor: not-allowed;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled * {
        color: #E3E3E3 !important; -webkit-text-fill-color: #E3E3E3 !important;
    }
    </style>
    """.replace("__BG_SVG__", bg_svg)

    st.markdown(page_css, unsafe_allow_html=True)
    st.markdown(bg3d_markup, unsafe_allow_html=True)

    # ---------------- Register form (logic unchanged) ----------------
    if not st.session_state.admin_logged_in:
        admin_login()
        st.stop()

    st.title("Register Certificate")

    st.write(
        "Enter the certificate details to register a new certificate."
    )

    # Certificate Type + form live in one card
    with st.container(key="reg_card"):
        certificate_type = st.selectbox(
            "Certificate Type",
            [
                "Degree Certificate",
                "Diploma Certificate",
                "Course Completion Certificate",
                "Other"
            ]
        )

        course_label = (
            "Which course did you complete?"
            if certificate_type == "Course Completion Certificate"
            else "Course / Degree"
        )
        course_label = (
                    "Which type of certificate is this?"
                    if certificate_type == "Other"
                    else "Course / Degree"
                )

        with st.form("certificate_form"):

            student_name = st.text_input("Student Name")

            institution = st.text_input("Institution Name")

            course = st.text_input(course_label)
            certificate_template = None

            issue_date = st.date_input(
                "Certificate Issue Date",
                value=date.today(),
                max_value=date.today()
            )

            submitted = st.form_submit_button(
                "Register Certificate"
            )
    if submitted:

        if (
                not student_name.strip()
                or not institution.strip()
                or not course.strip()
            ):
            st.error("Please fill in all required fields.")

        else:

            certificate_id = generate_certificate_id()

            certificate_data = {
                    "certificate_id": certificate_id,
                    "student_name": student_name.strip(),
                    "institution": institution.strip(),
                    "course": course.strip(),
                    "certificate_type": certificate_type,
                    "issue_date": str(issue_date)
                }

            certificate_hash = generate_hash(certificate_data)

            certificate_data["hash"] = certificate_hash

            try:
                # Register certificate hash on blockchain
                transaction_hash = blockchain.register_certificate(
                certificate_id,
                certificate_hash
            )

                # Save certificate details in database
                certificate_data["transaction_hash"] = transaction_hash
                    
                database.save_certificate(certificate_data)

                st.success("Certificate registered successfully!")
                    # Generate QR Code
                qr_url = f"https://accompanied-geology-screening-gratis.trycloudflare.com/?certificate_id={certificate_id}"            
                qr = qrcode.make(qr_url)

                qr_image = BytesIO()
                qr.save(qr_image, format="PNG")

                st.session_state.qr_image = qr_image.getvalue()
                st.session_state.qr_certificate_id = certificate_id

                st.image(qr_image.getvalue(), caption="Certificate QR Code", width=250)

                st.session_state.certificate_pdf = generate_certificate_pdf(
                certificate_data,
                st.session_state.qr_image,
                certificate_template
            )

                st.session_state.pdf_certificate_id = certificate_id

                st.write("**Certificate ID:**")
                st.code(certificate_id)

                st.write("**Certificate Hash:**")
                st.code(certificate_hash)

                st.write("**Blockchain Transaction Hash:**")
                st.code(transaction_hash)

                st.success("Certificate hash stored on blockchain!")

                st.info(
                        "Save the Certificate ID. You will need it "
                        "to verify this certificate."
                    )

            except Exception as e:
                st.error(f"Certificate registration failed: {e}")

    if "qr_image" in st.session_state:
        st.download_button(
            label="Download QR Code",
            data=st.session_state.qr_image,
            file_name=f"{st.session_state.qr_certificate_id}_QR.png",
            mime="image/png"
        )

        if "certificate_pdf" in st.session_state:
            st.download_button(
            label="Download PDF Certificate",
            data=st.session_state.certificate_pdf,
            file_name=f"{st.session_state.pdf_certificate_id}.pdf",
            mime="application/pdf"
        )

    # Stop here so nothing placed below the page blocks shows on this page
    # (this hides the stray "Verify Certificate" button).
    st.stop()
            
# ---------------- VERIFY CERTIFICATE ----------------

elif page == "Verify Certificate":

    from urllib.parse import quote
    # ------------------------------------------------------------------
    # Background artwork (same glowing data lines + dotted wave + orbs
    # as the Welcome page)
    # ------------------------------------------------------------------
    ref_dots = [
        (217, 222), (238, 196), (246, 220), (235, 247), (266, 123),
        (307, 313), (299, 347), (311, 343), (327, 336), (319, 370), (331, 366),
        (438, 168), (447, 193), (426, 297), (442, 318), (462, 359),
        (541, 188), (525, 329), (533, 366),
        (621, 88), (630, 116), (638, 196), (646, 225), (607, 247),
        (728, 339), (742, 348), (752, 323),
        (813, 180), (831, 147), (823, 205), (846, 208), (861, 231), (851, 256),
        (902, 146), (959, 250), (971, 222), (981, 299), (994, 266), (951, 293),
    ]

    svg_parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" '
        'viewBox="0 0 1000 600">',
        '<defs>'
        '<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="0" y2="460">'
        '<stop offset="0" stop-color="#19E6A1" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</linearGradient>'
        '<radialGradient id="g">'
        '<stop offset="0" stop-color="#7DFFD0" stop-opacity="0.95"/>'
        '<stop offset="0.35" stop-color="#19E6A1" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>',
    ]

    for px, py in ref_dots:
        x = (px - 147) / 921 * 1000
        y = (py - 49) / 611 * 600
        op = 0.22 if 250 < x < 750 else 0.8   # dimmer behind the content
        svg_parts.append(
            f'<g opacity="{op}">'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="460" '
            f'stroke="url(#l)" stroke-width="1"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2AF5B0"/>'
            f'</g>'
        )

    for opacity, dy in [(0.65, 0), (0.5, 14), (0.38, 28), (0.26, 42)]:
        svg_parts.append(
            f'<path d="M-20 {540 + dy} C 140 {400 + dy}, 300 {380 + dy}, 430 {470 + dy} '
            f'S 600 {560 + dy}, 700 {450 + dy} S 900 {380 + dy}, 1020 {500 + dy}" '
            f'fill="none" stroke="#19E6A1" stroke-opacity="{opacity}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-dasharray="0.1 5"/>'
        )

    for cx, cy, r in [(40, 490, 30), (150, 560, 34), (430, 500, 28), (505, 575, 40),
                      (640, 520, 46), (790, 545, 26), (870, 520, 30), (960, 585, 34)]:
        svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)"/>')

    svg_parts.append('</svg>')
    bg_svg = "data:image/svg+xml," + quote("".join(svg_parts), safe="")

    # ------------------------------------------------------------------
    # Theme. Text/UI colours come from the Magnific tokens:
    # #FFFFFF #E3E3E3 #C5C5C5 #101010 #5AA9D6, radius 8px / 16px / 9999px,
    # 4px spacing grid.
    # ------------------------------------------------------------------
    page_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap');

    /* ================= full-screen background ================= */
    html, body { background: #00030D !important; }
    html body .stApp {
        background:
            url("__BG_SVG__") center bottom / cover no-repeat,
            radial-gradient(ellipse 65% 45% at 50% 100%, rgba(25, 230, 161, 0.55), rgba(25, 230, 161, 0) 70%),
            linear-gradient(180deg, #00030D 0%, #00111B 60%, #002B25 100%) !important;
        background-attachment: fixed !important;
    }
    html body .stApp [data-testid="stAppViewContainer"],
    html body .stApp [data-testid="stMain"],
    html body .stApp [data-testid="stMainBlockContainer"],
    html body .stApp .main,
    html body .stApp .block-container { background: transparent !important; }
    html body .stApp, html body .stApp button, html body .stApp input, html body .stApp textarea {
        font-family: klarheit, 'Geist', 'Times New Roman', sans-serif !important;
    }

    /* ================= top bar + sidebar ================= */
    html body .stApp [data-testid="stHeader"] { background: transparent !important; }
    html body .stApp [data-testid="stHeader"] *, html body .stApp [data-testid="stToolbar"] * {
        color: #E3E3E3 !important; fill: #E3E3E3 !important;
    }
    html body .stApp [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #00070F 0%, #00141A 55%, #00231D 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.12);
    }
    html body .stApp [data-testid="stSidebar"] > div:first-child,
    html body .stApp [data-testid="stSidebarContent"] { background: transparent !important; }

    /* ================= text ================= */
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"],
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] *,
    html body .stApp.stApp.stApp [data-testid="stWidgetLabel"], html body .stApp.stApp.stApp [data-testid="stWidgetLabel"] *,
    html body .stApp.stApp.stApp label, html body .stApp.stApp.stApp label * { color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] strong { color: #FFFFFF !important; font-weight: 600; }
    html body .stApp.stApp.stApp h1, html body .stApp.stApp.stApp h2, html body .stApp.stApp.stApp h3,
    html body .stApp.stApp.stApp [data-testid="stHeading"], html body .stApp.stApp.stApp [data-testid="stHeading"] *,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h1,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h2,
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] h3 { color: #FFFFFF !important; font-weight: 600 !important; }
    html body .stApp.stApp.stApp hr { border-color: rgba(255, 255, 255, 0.16) !important; }
    html body .stApp.stApp.stApp [data-testid="stMarkdownContainer"] code {
        background: rgba(255, 255, 255, 0.14) !important;
        color: #FFFFFF !important;
        border-radius: 4px !important;
        padding: 2px 6px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCaptionContainer"], html body .stApp.stApp.stApp [data-testid="stCaptionContainer"] * { color: #C5C5C5 !important; }

    /* ================= metric card ================= */
    html body .stApp.stApp.stApp [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: none !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stMetric"] * { background: transparent !important; }
    html body .stApp.stApp.stApp [data-testid="stMetricLabel"], html body .stApp.stApp.stApp [data-testid="stMetricLabel"] * {
        color: #C5C5C5 !important; opacity: 1 !important; font-size: 16px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stMetricValue"], html body .stApp.stApp.stApp [data-testid="stMetricValue"] * {
        color: #FFFFFF !important; opacity: 1 !important;
        font-size: 56px !important; line-height: 64px !important; font-weight: 600 !important;
    }

    /* ================= status messages ================= */
    html body .stApp.stApp.stApp [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        overflow: hidden;
    }
    html body .stApp.stApp.stApp [data-testid="stAlert"] * {
        background: transparent !important; color: #FFFFFF !important; opacity: 1 !important;
    }

    /* ================= expanders (certificate cards) ================= */
    html body .stApp.stApp.stApp [data-testid="stExpander"] details {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] details:hover {
        background: rgba(255, 255, 255, 0.09) !important;
        border-color: rgba(255, 255, 255, 0.32) !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary { padding: 16px 24px !important; border-radius: 16px; }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary, html body .stApp.stApp.stApp [data-testid="stExpander"] summary * {
        color: #FFFFFF !important; fill: #FFFFFF !important; background: transparent !important;
    }
    html body .stApp.stApp.stApp [data-testid="stExpander"] summary:focus-visible { outline: 2px solid #5AA9D6; outline-offset: 2px; }
    html body .stApp.stApp.stApp [data-testid="stExpanderDetails"] { padding: 0 24px 24px 24px !important; }

    /* ================= hash / code boxes ================= */
    html body .stApp.stApp.stApp [data-testid="stCode"] {
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stCode"], html body .stApp.stApp.stApp [data-testid="stCode"] pre, html body .stApp.stApp.stApp [data-testid="stCode"] code {
        background: rgba(0, 3, 13, 0.7) !important;
        color: #E3E3E3 !important;
        white-space: pre-wrap !important;
        word-break: break-all !important;
    }

    /* ================= form card ================= */
    html body .stApp.stApp.stApp [data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }

    /* ================= text / password / date / dropdown fields ================= */
    /* 1) everything inside a field widget: transparent, white text */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] *, html body .stApp.stApp.stApp [data-testid="stTextArea"] *,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] *, html body .stApp.stApp.stApp [data-testid="stDateInput"] *,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] *, html body .stApp.stApp.stApp [data-testid="stMultiSelect"] * {
        background: transparent !important;
        background-image: none !important;
        box-shadow: none !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
    }
    /* 2) the boxes around the typed value: solid dark */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stTextArea"] div:has(> textarea),
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] div:has(> input),
    html body .stApp.stApp.stApp [data-testid="stDateInput"] div:has(> input) {
        background: #0B1A21 !important;
        border: 0 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"],
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"],
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"],
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        background: #0B1A21 !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 8px !important;
    }
    /* 3) focus ring */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stTextArea"] [data-testid="stTextAreaRootElement"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
    html body .stApp.stApp.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
        border-color: #5AA9D6 !important;
        box-shadow: 0 0 0 2px #5AA9D6 !important;
    }
    /* 4) icons, placeholder, autofill */
    html body .stApp.stApp.stApp [data-testid="stTextInput"] svg, html body .stApp.stApp.stApp [data-testid="stNumberInput"] svg,
    html body .stApp.stApp.stApp [data-testid="stDateInput"] svg, html body .stApp.stApp.stApp [data-testid="stSelectbox"] svg,
    html body .stApp.stApp.stApp [data-testid="stMultiSelect"] svg { fill: #E3E3E3 !important; color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp input::placeholder, html body .stApp.stApp.stApp textarea::placeholder {
        color: #AAAAAA !important; -webkit-text-fill-color: #AAAAAA !important; opacity: 1 !important;
    }
    html body .stApp.stApp.stApp input:-webkit-autofill {
        -webkit-box-shadow: 0 0 0 1000px #0B1A21 inset !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

        html body [data-baseweb="popover"] [data-baseweb="menu"],
    html body [data-baseweb="popover"] ul[role="listbox"] {
        background: #00141A !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
    }
    html body [data-baseweb="popover"] li,
    html body [data-baseweb="popover"] li * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
    }
    html body [data-baseweb="popover"] li:hover,
    html body [data-baseweb="popover"] li[aria-selected="true"] {
        background: rgba(255, 255, 255, 0.12) !important;
    }

    /* ================= date picker popup ================= */
    html body [data-baseweb="calendar"], html body [data-baseweb="calendar"] > div {
        background: #00141A !important;
    }
    html body [data-baseweb="calendar"] * { color: #E3E3E3 !important; }
    html body [data-baseweb="calendar"] button,
    html body [data-baseweb="calendar"] div[role="gridcell"] { background: transparent !important; }
    html body [data-baseweb="calendar"] [aria-selected="true"],
    html body [data-baseweb="calendar"] [aria-selected="true"] * {
        background: #5AA9D6 !important; color: #101010 !important;
    }

    /* ================= QR image ================= */
    html body .stApp.stApp.stApp [data-testid="stImage"] img { background: #FFFFFF; padding: 16px; border-radius: 16px; }

    /* ================= buttons ================= */
    html body .stApp.stApp.stApp .stButton > button,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button {
        background: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 9999px !important;
        padding: 12px 24px !important;
        font-size: 16px; line-height: 24px; font-weight: 600;
        box-shadow: none !important;
        transition: background-color 0.15s cubic-bezier(0.4, 0, 0.2, 1),
                    border-color 0.15s cubic-bezier(0.4, 0, 0.2, 1);
    }
    html body .stApp.stApp.stApp .stButton > button, html body .stApp.stApp.stApp .stButton > button *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button, html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button, html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button * {
        color: #101010 !important;
        -webkit-text-fill-color: #101010 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:hover,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:hover,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:hover {
        background: #E3E3E3 !important; border-color: #E3E3E3 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:focus-visible,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:focus-visible {
        outline: 2px solid #5AA9D6 !important; outline-offset: 2px !important;
    }
    html body .stApp.stApp.stApp .stButton > button:active,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:active,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:active {
        background: #C5C5C5 !important; border-color: #C5C5C5 !important;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled {
        background: #737373 !important; border-color: #737373 !important; cursor: not-allowed;
    }
    html body .stApp.stApp.stApp .stButton > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stFormSubmitButton"] > button:disabled *,
    html body .stApp.stApp.stApp [data-testid="stDownloadButton"] > button:disabled * {
        color: #E3E3E3 !important; -webkit-text-fill-color: #E3E3E3 !important;
    }
    /* ================= file uploader ================= */
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px dashed rgba(255, 255, 255, 0.32) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
    }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] small,
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] small * { color: #C5C5C5 !important; -webkit-text-fill-color: #C5C5C5 !important; }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] svg { fill: #E3E3E3 !important; }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] button {
        background: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 9999px !important;
        padding: 8px 24px !important;
    }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] button,
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] button * {
        color: #101010 !important;
        -webkit-text-fill-color: #101010 !important;
        font-weight: 600 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] button:hover { background: #E3E3E3 !important; border-color: #E3E3E3 !important; }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderDropzone"] button:focus-visible { outline: 2px solid #5AA9D6 !important; outline-offset: 2px !important; }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderFile"],
    html body .stApp.stApp.stApp [data-testid="stFileUploaderFile"] * {
        background: transparent !important;
        color: #E3E3E3 !important;
        -webkit-text-fill-color: #E3E3E3 !important;
    }
    html body .stApp.stApp.stApp [data-testid="stFileUploaderFile"] svg { fill: #E3E3E3 !important; }
    </style>
    """.replace("__BG_SVG__", bg_svg)

    st.markdown(page_css, unsafe_allow_html=True)
    
    # =====================================================================
    # VERIFY PAGE - 3D ANIMATED BACKGROUND
    # =====================================================================

    import random as _random
    from urllib.parse import quote as _quote

    _ref_dots = [
        (217, 222), (238, 196), (246, 220), (235, 247), (266, 123),
        (307, 313), (299, 347), (311, 343), (327, 336), (319, 370), (331, 366),
        (438, 168), (447, 193), (426, 297), (442, 318), (462, 359),
        (541, 188), (525, 329), (533, 366),
        (621, 88), (630, 116), (638, 196), (646, 225), (607, 247),
        (728, 339), (742, 348), (752, 323),
        (813, 180), (831, 147), (823, 205), (846, 208), (861, 231), (851, 256),
        (902, 146), (959, 250), (971, 222), (981, 299), (994, 266), (951, 293),
    ]

    _SPEED = 1.0
    _rr = _random.Random(3)
    _EASE = 'calcMode="spline" keyTimes="0;0.25;0.5;0.75;1" keySplines="{0}"'.format(
        ";".join(["0.45 0 0.55 1"] * 4)
    )

    _DEFS = (
        '<defs><linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="60" x2="0" y2="460">'
        '<stop offset="0" stop-color="#19E6A1" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="g"><stop offset="0" stop-color="#7DFFD0" stop-opacity="0.95"/>'
        '<stop offset="0.35" stop-color="#19E6A1" stop-opacity="0.45"/>'
        '<stop offset="1" stop-color="#19E6A1" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="s" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#B9FFE9"/>'
        '<stop offset="0.45" stop-color="#2AF5B0"/><stop offset="1" stop-color="#0E9F70"/></radialGradient></defs>'
    )

    def _layer(inner):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600">'
            + _DEFS + inner + "</svg>"
        )
        return "data:image/svg+xml," + _quote(svg, safe="")

    def _osc(attr, base, amp, dur, beg):
        """Smooth back-and-forth movement around the original position."""
        amp, dur = amp * _SPEED, dur / _SPEED
        v = ";".join(f"{base + k * amp:.1f}" for k in (0, -1, 0, 1, 0))
        return (
            f'<animate attributeName="{attr}" values="{v}" dur="{dur:.1f}s" '
            f'begin="-{beg:.1f}s" repeatCount="indefinite" {_EASE}/>'
        )

    _P = 900

    # 1) Data lines and dots
    _groups = {-420: "", -200: "", 60: ""}

    for n, (px, py) in enumerate(_ref_dots):
        x = (px - 147) / 921 * 1000
        y = (py - 49) / 611 * 600
        op = 0.22 if 250 < x < 750 else 0.8
        a, d, b = _rr.uniform(4, 8), _rr.uniform(6, 10), _rr.uniform(0, 10)
        z = (-420, -200, 60)[n % 3]

        _groups[z] += (
            f'<g opacity="{op}"><line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="460" '
            f'stroke="url(#l)" stroke-width="1">{_osc("y1", y, a, d, b)}</line>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="url(#s)">{_osc("cy", y, a, d, b)}</circle></g>'
        )

    _layers = [(_layer(inner), z) for z, inner in _groups.items()]

    # 2) Dotted waves
    for i, (opacity, dy) in enumerate([(0.65, 0), (0.5, 14), (0.38, 28), (0.26, 42)]):
        dur = 15 + i * 2.5

        w = (
            f'<path d="M-20 {540 + dy} C 140 {400 + dy}, 300 {380 + dy}, 430 {470 + dy} '
            f'S 600 {560 + dy}, 700 {450 + dy} S 900 {380 + dy}, 1020 {500 + dy}" '
            f'fill="none" stroke="#19E6A1" stroke-opacity="{opacity}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-dasharray="0.1 5">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-51" dur="{(9 + i * 2) / _SPEED:.1f}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;-{10 * _SPEED:.0f} -{12 * _SPEED:.0f};0 0;{10 * _SPEED:.0f} {12 * _SPEED:.0f};0 0" '
            f'dur="{dur / _SPEED:.1f}s" begin="-{i * 3}s" repeatCount="indefinite" {_EASE}/></path>'
        )

        _layers.append((_layer(w), (-260, -130, 0, 130)[i]))

    # 3) Glow orbs
    _o = [""] * 2

    for n, (cx, cy, r) in enumerate([
        (40, 490, 30), (150, 560, 34), (430, 500, 28), (505, 575, 40),
        (640, 520, 46), (790, 545, 26), (870, 520, 30), (960, 585, 34)
    ]):
        d, b = 7 + (n % 4) * 1.5, n * 1.7

        _o[n % 2] += (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g)">'
            f'{_osc("cx", cx, 18, d, b)}'
            f'{_osc("cy", cy, 6, d * 1.3, b)}'
            f'{_osc("r", r, r * 0.12, d * 0.8, b)}</circle>'
        )

    _layers += [(_layer(_o[0]), 150), (_layer(_o[1]), 280)]
    _layers.sort(key=lambda t: t[1])

    anim_html = (
        '<div class="cc3d"><div class="cc-world">'
        + "".join(f'<div class="cc-l cc-l{i}"></div>' for i in range(len(_layers)))
        + '</div></div>'
    )

    _layer_css = "".join(
        f'.cc-l{i} {{ background-image: url("{u}"); transform: translateZ({z}px) scale({(_P - z) / _P:.4f}); }}\n'
        for i, (u, z) in enumerate(_layers)
    )

    anim_css = """
    <style>
    html body .stApp.stApp {
        background:
            radial-gradient(ellipse 65% 45% at 50% 100%, rgba(25, 230, 161, 0.55), rgba(25, 230, 161, 0) 70%),
            linear-gradient(180deg, #00030D 0%, #00111B 60%, #002B25 100%) !important;
        background-attachment: fixed !important;
    }
    html body .stApp [data-testid="stAppViewContainer"] { isolation: isolate; }
    div[data-testid="stElementContainer"]:has(.cc3d), .element-container:has(.cc3d) {
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    .cc3d {
        position: fixed;
        inset: 0;
        z-index: -1;
        overflow: hidden;
        pointer-events: none;
        perspective: __P__px;
        perspective-origin: 50% 60%;
    }
    .cc-world {
        position: absolute;
        inset: 0;
        transform-style: preserve-3d;
        animation: cc-sway 14s ease-in-out infinite alternate;
    }
    @keyframes cc-sway {
        from { transform: rotateY(-6deg) rotateX(2deg); }
        to { transform: rotateY(6deg) rotateX(-2deg); }
    }
    .cc-l {
        position: absolute;
        inset: 0;
        background-size: cover;
        background-position: center bottom;
        background-repeat: no-repeat;
        transform-origin: 50% 60%;
    }
    </style>
    """.replace("__P__", str(_P))

    anim_css = anim_css.replace("</style>", _layer_css + "</style>")

    st.markdown(anim_css, unsafe_allow_html=True)
    st.markdown(anim_html, unsafe_allow_html=True)


    st.title("Verify Certificate")

    # PDF Upload Verification
    st.subheader("Upload Certificate PDF")

    uploaded_file = st.file_uploader(
        "Choose your certificate PDF",
        type=["pdf"],
        key="verify_certificate_pdf"
    )

    if uploaded_file is not None:
        try:
            reader = PdfReader(uploaded_file)
            metadata = reader.metadata
            subject = metadata.subject if metadata else ""

            if not subject.startswith("CERTICHAIN|"):
                st.error("Invalid certificate: Verification data not found.")
                st.stop()

            import json
            pdf_data = json.loads(subject.replace("CERTICHAIN|", "", 1))

            pdf_text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )
            st.code(pdf_text)

            import re
 
            id_match = re.search(
            r"(?:Certificate ID|ID)\s*:\s*(CERT-\d+)",
            pdf_text,
            re.IGNORECASE
        )

            hash_match = re.search(
            r"(?:Certificate Hash|HASH)\s*:\s*([a-fA-F0-9]{64})",
            pdf_text,
            re.IGNORECASE
        )

            
            if id_match and hash_match:
                uploaded_id = id_match.group(1).strip().upper()
                uploaded_hash = hash_match.group(1).strip()

                certificate = database.get_certificate(uploaded_id)

                if certificate:
                    certificate_data = {
                        "certificate_id": certificate["certificate_id"],
                        "student_name": certificate["student_name"],
                        "institution": certificate["institution"],
                        "course": certificate["course"],
                        "certificate_type": certificate["certificate_type"],
                        "issue_date": certificate["issue_date"]
                    }

                    current_hash = generate_hash(certificate_data)

                    # Check PDF metadata against database
                    metadata_matches = (
                        pdf_data.get("certificate_id") == certificate["certificate_id"]
                        and pdf_data.get("student_name") == certificate["student_name"]
                        and pdf_data.get("institution") == certificate["institution"]
                        and pdf_data.get("course") == certificate["course"]
                        and pdf_data.get("certificate_type") == certificate["certificate_type"]
                        and pdf_data.get("issue_date") == certificate["issue_date"]
                        and pdf_data.get("certificate_hash") == certificate["certificate_hash"]
                    )

                    # Check visible PDF details
                    def normalize_text(value):
                        return re.sub(r"\s+", " ", str(value)).strip().casefold()

                    normalized_pdf = normalize_text(pdf_text)

                    visible_course = (
                        certificate["course"]
                        if certificate["course"]
                        else certificate["certificate_type"]
                    )

                    visible_details_match = all(
                        normalize_text(value) in normalized_pdf
                        for value in [
                            certificate["student_name"],
                            certificate["institution"],
                            visible_course,
                            certificate["issue_date"]
                        ]
                        if value
                    )

                    if (
                        uploaded_id == certificate["certificate_id"]
                        and uploaded_hash == certificate["certificate_hash"]
                        and metadata_matches
                        and visible_details_match
                        and current_hash == certificate["certificate_hash"]
                        and blockchain.verify_certificate(uploaded_id, current_hash)
                    ):
                        st.success("Uploaded Certificate is VALID.")
                        st.write("**Student Name:**", certificate["student_name"])
                        st.write("**Institution:**", certificate["institution"])
                        st.write("**Course:**", certificate["course"])
                        st.write("**Certificate ID:**", uploaded_id)
                    else:
                        st.error("Certificate is INVALID or has been modified.")
                else:
                    st.error("Certificate ID not found in database.")
            else:
                st.error("Invalid certificate PDF. ID or hash not found.")


        except Exception as e:
            st.error(f"Unable to read PDF: {e}")

    # Certificate ID Verification
    st.markdown("---")
    st.subheader("Verify Using Certificate ID")

    certificate_id = st.text_input(
        "Enter Certificate ID",
        value=st.query_params.get("certificate_id", ""),
        placeholder="Example: CERT-1001"
    )

    auto_verify = bool(st.query_params.get("certificate_id"))

    if st.button("Verify Certificate") or auto_verify:
        certificate_id = certificate_id.strip().upper()

        if not certificate_id:
            st.warning("Please enter a Certificate ID.")

        else:
            certificate = database.get_certificate(certificate_id)

            if certificate:
                certificate_data = {
                    "certificate_id": certificate["certificate_id"],
                    "student_name": certificate["student_name"],
                    "institution": certificate["institution"],
                    "course": certificate["course"],
                    "certificate_type": certificate["certificate_type"],
                    "issue_date": certificate["issue_date"]
                }

                current_hash = generate_hash(certificate_data)

                if (
                    current_hash == certificate["certificate_hash"]
                    and blockchain.verify_certificate(certificate_id, current_hash)
                ):
                    st.success("Certificate is VALID.")

                    st.markdown("---")
                    st.subheader("Certificate Details")

                    st.write("**Student Name:**", certificate["student_name"])
                    st.write("**Institution:**", certificate["institution"])
                    st.write("**Course:**", certificate["course"])
                    st.write("**Certificate Type:**", certificate["certificate_type"])
                    st.write("**Issue Date:**", certificate["issue_date"])

                    st.write("**Certificate Hash:**")
                    st.code(certificate["certificate_hash"])

                else:
                    st.error("Certificate verification failed. The certificate data may have changed.")

            else:
                st.error("Certificate ID not found.")

# ---------------- END OF APPLICATION ----------------