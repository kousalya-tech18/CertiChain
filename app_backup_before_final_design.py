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



def generate_certificate_pdf(certificate, qr_image_bytes, template_name):

    import math

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)

    # Two reference designs
    if template_name == "Design 1 - Floral Lavender":
        bg = HexColor("#FFFCFA")
        primary = HexColor("#49316F")
        accent = HexColor("#A58BC1")
        dark = HexColor("#35234F")
        design = 1
    else:
        bg = HexColor("#FFF9E9")
        primary = HexColor("#102B50")
        accent = HexColor("#D5A52D")
        dark = HexColor("#17365D")
        design = 2

    cert_type = certificate["certificate_type"]

    if "Degree" in cert_type:
        title = "DEGREE CERTIFICATE"
    elif "Course" in cert_type:
        title = "COURSE COMPLETION CERTIFICATE"
    elif "Internship" in cert_type:
        title = "INTERNSHIP CERTIFICATE"
    elif "Workshop" in cert_type:
        title = "WORKSHOP CERTIFICATE"
    else:
        title = "CERTIFICATE OF ACHIEVEMENT"

    pdf.setTitle(title + " - " + certificate["certificate_id"])

    # Helper for decorative flowers
    def flower(cx, cy, size, color):
        pdf.saveState()
        pdf.setFillColor(color)

        for angle in range(0, 360, 60):
            pdf.saveState()
            pdf.translate(cx, cy)
            pdf.rotate(angle)
            pdf.ellipse(
                -size * 0.30, size * 0.12,
                size * 0.30, size,
                fill=1, stroke=0
            )
            pdf.restoreState()

        pdf.setFillColor(accent)
        pdf.circle(cx, cy, size * 0.22, fill=1, stroke=0)
        pdf.restoreState()

    # Helper for decorative leaves
    def leaf(x, y, angle, size, color):
        pdf.saveState()
        pdf.translate(x, y)
        pdf.rotate(angle)
        pdf.setFillColor(color)
        pdf.ellipse(
            -size / 2, 0,
            size / 2, size * 1.5,
            fill=1, stroke=0
        )
        pdf.restoreState()

    # Helper for centered text that fits
    def fitted_text(value, y, font, size, max_width, color):
        value = str(value)
        while size > 7 and pdf.stringWidth(value, font, size) > max_width:
            size -= 1

        pdf.setFillColor(color)
        pdf.setFont(font, size)
        pdf.drawCentredString(width / 2, y, value)

    # Background
    pdf.setFillColor(bg)
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    if design == 1:

        # FLORAL LAVENDER DESIGN

        # Double decorative border
        pdf.setStrokeColor(primary)
        pdf.setLineWidth(3)
        pdf.rect(12, 12, width-24, height-24)

        pdf.setStrokeColor(accent)
        pdf.setLineWidth(1)
        pdf.rect(19, 19, width-38, height-38)

        pdf.setStrokeColor(HexColor("#D8C9E5"))
        pdf.setLineWidth(0.7)
        pdf.rect(27, 27, width-54, height-54)

        # Floral corner decorations
        for x, y, direction in [
            (35, 35, 1),
            (width-35, 35, -1),
            (35, height-35, 1),
            (width-35, height-35, -1)
        ]:
            for i in range(5):
                px = x + direction * (i * 11)
                py = y + (i * 8)

                flower(px, py, 10, accent)
                leaf(
                    px + direction * 8,
                    py + 8,
                    direction * 45,
                    8,
                    HexColor("#758C67")
                )

            flower(
                x + direction * 43,
                y + 35,
                12,
                HexColor("#8D6BAE")
            )

        # Side floral branches
        for y in range(110, 470, 65):
            flower(39, y, 8, accent)
            flower(width-39, y, 8, accent)

        # Brand header
        pdf.setFillColor(primary)
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawCentredString(width/2, height-65, "✦ CertiChain ✦")

        pdf.setFont("Helvetica", 7)
        pdf.drawCentredString(
            width/2, height-79,
            "Blockchain-Based Certificate Verification System"
        )

        # Elegant title
        fitted_text(
            "Certificate of Achievement",
            405,
            "Times-Italic",
            29,
            570,
            primary
        )

        pdf.setStrokeColor(accent)
        pdf.setLineWidth(1)
        pdf.line(width/2-100, 390, width/2+100, 390)

        # Presentation text
        pdf.setFillColor(dark)
        pdf.setFont("Times-Italic", 12)
        pdf.drawCentredString(
            width/2, 365,
            "This certificate is proudly presented to"
        )

        # Student name
        fitted_text(
            certificate["student_name"],
            330,
            "Times-BoldItalic",
            26,
            550,
            primary
        )

        pdf.setStrokeColor(accent)
        pdf.line(width/2-145, 316, width/2+145, 316)

        # Course information
        pdf.setFillColor(dark)
        pdf.setFont("Times-Roman", 11)
        pdf.drawCentredString(
            width/2, 287,
            "has successfully completed the requirements for"
        )

        fitted_text(
            certificate["course"],
            263,
            "Times-Bold",
            16,
            520,
            primary
        )

        fitted_text(
            certificate["institution"],
            240,
            "Times-Roman",
            11,
            500,
            dark
        )

        # Decorative footer separator
        pdf.setStrokeColor(accent)
        pdf.line(65, 110, width-65, 110)

    else:

        # ROYAL NAVY AND GOLD DESIGN

        # Strong diagonal top-left decoration
        def polygon(points, color):
            path = pdf.beginPath()
            path.moveTo(points[0][0], points[0][1])

            for x, y in points[1:]:
                path.lineTo(x, y)

            path.close()
            pdf.setFillColor(color)
            pdf.drawPath(path, fill=1, stroke=0)

        polygon(
            [(12, height-12), (185, height-12), (12, height-145)],
            primary
        )

        polygon(
            [(12, height-12), (120, height-12), (12, height-95)],
            accent
        )

        # Bottom diagonal navy and gold bands
        polygon(
            [(12, 12), (235, 12), (12, 125)],
            primary
        )

        polygon(
            [(12, 12), (155, 12), (12, 90)],
            accent
        )

        polygon(
            [(width-12, 12), (width-230, 12),
             (width-12, 115)],
            primary
        )

        polygon(
            [(width-12, 12), (width-150, 12),
             (width-12, 78)],
            accent
        )

        # Outer border
        pdf.setStrokeColor(primary)
        pdf.setLineWidth(3)
        pdf.rect(12, 12, width-24, height-24)

        pdf.setStrokeColor(accent)
        pdf.setLineWidth(1)
        pdf.rect(21, 21, width-42, height-42)

        # Graduation cap
        cap_x = width / 2
        cap_y = height - 90

        polygon(
            [
                (cap_x-29, cap_y+8),
                (cap_x, cap_y+24),
                (cap_x+29, cap_y+8),
                (cap_x, cap_y-7)
            ],
            primary
        )

        polygon(
            [
                (cap_x-20, cap_y+2),
                (cap_x-18, cap_y-12),
                (cap_x+18, cap_y-12),
                (cap_x+20, cap_y+2)
            ],
            accent
        )

        pdf.setStrokeColor(accent)
        pdf.setLineWidth(2)
        pdf.line(cap_x+27, cap_y+8, cap_x+34, cap_y-17)
        pdf.circle(cap_x+34, cap_y-19, 3, fill=1, stroke=0)

        # Laurel wreath
        for i in range(7):
            angle = 45 + i * 17
            x = cap_x - 45 - i * 3
            y = cap_y + 4 + i * 8
            leaf(x, y, angle, 8, accent)

            x2 = cap_x + 45 + i * 3
            leaf(x2, y, -angle, 8, accent)

        # Brand
        pdf.setFillColor(primary)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawCentredString(width/2, height-155, "CertiChain")

        pdf.setFont("Helvetica", 7)
        pdf.drawCentredString(
            width/2, height-169,
            "BLOCKCHAIN-BASED CERTIFICATE VERIFICATION SYSTEM"
        )

        # Gold ribbon
        ribbon_y = 365

        polygon(
            [
                (width/2-205, ribbon_y+19),
                (width/2+205, ribbon_y+19),
                (width/2+225, ribbon_y),
                (width/2+205, ribbon_y-19),
                (width/2-205, ribbon_y-19),
                (width/2-225, ribbon_y)
            ],
            accent
        )

        pdf.setFillColor(primary)
        pdf.setFont("Helvetica-Bold", 17)
        pdf.drawCentredString(width/2, ribbon_y-6, title)

        # Presentation text
        pdf.setFillColor(dark)
        pdf.setFont("Times-Italic", 12)
        pdf.drawCentredString(
            width/2, 326,
            "This certificate is proudly presented to"
        )

        # Student name
        fitted_text(
            certificate["student_name"],
            290,
            "Times-BoldItalic",
            26,
            540,
            primary
        )

        pdf.setStrokeColor(accent)
        pdf.line(width/2-145, 276, width/2+145, 276)

        # Course information
        pdf.setFillColor(dark)
        pdf.setFont("Times-Roman", 11)
        pdf.drawCentredString(
            width/2, 248,
            "For successfully completing the requirements of"
        )

        fitted_text(
            certificate["course"],
            222,
            "Times-Bold",
            16,
            530,
            primary
        )

        fitted_text(
            certificate["institution"],
            199,
            "Times-Roman",
            11,
            510,
            dark
        )

        # Footer separator
        pdf.setStrokeColor(accent)
        pdf.line(75, 110, width-75, 110)

    # Common footer for both designs

    pdf.setFillColor(primary)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(75, 88, "ISSUE DATE")

    pdf.setFont("Helvetica", 9)
    pdf.drawString(75, 73, str(certificate["issue_date"]))

    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(220, 88, "CERTIFICATE ID")

    pdf.setFont("Helvetica", 8)
    pdf.drawString(220, 73, str(certificate["certificate_id"]))

    # Authorized signature
    pdf.setStrokeColor(accent)
    pdf.line(width-305, 88, width-175, 88)

    pdf.setFillColor(primary)
    pdf.setFont("Helvetica-Bold", 7)
    pdf.drawCentredString(
        width-240, 73,
        "AUTHORIZED SIGNATURE"
    )

    # QR code
    qr = ImageReader(BytesIO(qr_image_bytes))

    pdf.drawImage(
        qr,
        width-115,
        52,
        width=48,
        height=48,
        preserveAspectRatio=True,
        mask="auto"
    )

    pdf.setFillColor(primary)
    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawCentredString(
        width-91, 44,
        "SCAN TO VERIFY"
    )

    # Blockchain hash
    pdf.setFillColor(primary)
    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawString(75, 35, "BLOCKCHAIN HASH:")

    pdf.setFont("Helvetica", 5.5)
    pdf.drawString(
        155, 35,
        str(certificate["hash"])[:65]
    )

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

/* Page background */
.stApp {
    background: #F4F8F5 !important;
}

/* Main text */
.main h1, .main h2, .main h3,
.main p, .main label {
    color: inherit;
}

/* Hero banner */
.cert-hero {
    background: linear-gradient(120deg, #12372A, #276749);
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
.stDateInput input {
    background: white !important;
    color: #12372A !important;
}

/* Dropdown */
div[data-baseweb="select"] > div {
    background: white !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: #198754 !important;
    color: white !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 10px;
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
    number = 1001 + len(database.get_all_certificates())
    return f"CERT-{number}"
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
if st.session_state.admin_logged_in:
    if st.sidebar.button("Logout"):
        st.session_state.admin_logged_in = False
        st.rerun()

st.sidebar.title("CertiChain")
st.sidebar.caption("Certificate Verification System")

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

st.sidebar.markdown("---")
st.sidebar.markdown(
    "Secure certificate verification using blockchain technology."
)

# ---------------- HOME PAGE ----------------

if page == "Home":

    # HOMEPAGE CSS
    st.html("""
    <style>
    .stApp {
        background: #f2f8f4 !important;
    }

    [data-testid="stSidebar"] {
        background: #003b29 !important;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .cc-status {
        text-align: right;
        margin-bottom: 18px;
    }

    .cc-status span {
        display: inline-block;
        background: #d8f8e5;
        color: #087443;
        padding: 9px 15px;
        border-radius: 25px;
        font-size: 12px;
        font-weight: 800;
    }

    .cc-hero {
        background:
            radial-gradient(circle at 85% 20%, #75e8ac 0%, transparent 35%),
            linear-gradient(120deg, #e4fff0, #a8e9c7 55%, #08734b);
        border-radius: 22px;
        padding: 28px;
        min-height: 330px;
        display: flex;
        align-items: center;
        gap: 15px;
        box-shadow: 0 8px 25px #003b2918;
        box-sizing: border-box;
    }

    .cc-copy {
        width: 62%;
    }

    .cc-kicker {
        display: inline-block;
        background: #d0f8df;
        color: #087443;
        padding: 8px 12px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 800;
        margin-bottom: 18px;
    }

    .cc-heading {
        color: #092d20 !important;
        font-size: clamp(25px, 3vw, 38px);
        line-height: 1.15;
        font-weight: 850;
        margin: 0 0 15px;
    }

    .cc-heading span {
        color: #087b45;
    }

    .cc-description {
        color: #244d3b !important;
        font-size: 14px;
        line-height: 1.7;
    }

    .cc-hero-button {
        display: inline-block;
        margin-top: 15px;
        background: #07864e;
        color: white;
        padding: 12px 18px;
        border-radius: 25px;
        font-size: 13px;
        font-weight: 800;
    }

    .cc-art {
        width: 38%;
        height: 260px;
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .cc-shield {
        position: absolute;
        top: 5px;
        right: 5px;
        font-size: 100px;
    }

    .cc-document {
        position: absolute;
        bottom: 8px;
        left: 0;
        width: 175px;
        padding: 17px 10px;
        background: #fffdf5;
        border: 3px solid #d5ad63;
        border-radius: 12px;
        text-align: center;
        transform: rotate(-7deg);
        box-shadow: 0 10px 20px #0003;
        box-sizing: border-box;
    }

    .cc-document h3 {
        color: #14532d;
        font-size: 16px;
    }

    .cc-document p {
        color: #52665b;
        font-size: 11px;
    }

    .cc-seal {
        font-size: 35px;
    }

    .cc-quick-head {
        background: #003b29;
        color: white;
        padding: 17px;
        border-radius: 15px 15px 0 0;
        font-size: 16px;
        font-weight: 800;
    }

    .cc-quick-body {
        background: white;
        border: 1px solid #b7e9cd;
        border-radius: 0 0 15px 15px;
        padding: 20px 12px;
        min-height: 185px;
        text-align: center;
    }

    .cc-qr-icon {
        font-size: 55px;
        margin: 8px;
    }

    .cc-quick-body h3 {
        color: #102d20;
        font-size: 17px;
    }

    .cc-section-title {
        color: #064e36;
        font-size: 23px;
        font-weight: 850;
        margin: 28px 0 15px;
    }

    .cc-feature {
        background: white;
        border: 1px solid #c9efda;
        border-radius: 15px;
        padding: 18px 10px;
        min-height: 145px;
        text-align: center;
        box-shadow: 0 4px 13px #00462810;
    }

    .cc-feature-icon {
        background: #d9f9e7;
        border-radius: 50%;
        width: 48px;
        height: 48px;
        margin: 0 auto 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }

    .cc-feature h3 {
        color: #064e36;
        font-size: 14px;
    }

    .cc-feature p {
        color: #52665b;
        font-size: 11px;
        line-height: 1.5;
    }

    .cc-work {
        background: linear-gradient(110deg, white, #d8f9e7);
        border: 1px solid #a7e8c4;
        border-radius: 16px;
        padding: 20px;
        margin-top: 25px;
    }

    .cc-work h3 {
        color: #064e36;
        font-size: 19px;
    }

    .cc-work-flow {
        display: flex;
        justify-content: space-around;
        align-items: center;
        flex-wrap: wrap;
        gap: 15px;
    }

    .cc-step {
        color: #164b34;
        font-size: 13px;
        font-weight: 800;
        text-align: center;
        min-width: 120px;
    }

    .cc-step-number {
        display: flex;
        align-items: center;
        justify-content: center;
        background: #006b42;
        color: white;
        border-radius: 50%;
        width: 32px;
        height: 32px;
        margin: 0 auto 8px;
    }

    .cc-step p {
        font-size: 11px;
        font-weight: 400;
        color: #52665b;
    }

    .cc-arrow {
        color: #07964f;
        font-size: 25px;
    }

    @media (max-width: 700px) {
        .cc-hero {
            flex-direction: column;
        }

        .cc-copy, .cc-art {
            width: 100%;
        }
    }
    </style>
    """)

    # TOP STATUS
    st.html("""
    <div class="cc-status">
        <span> BLOCKCHAIN CERTIFICATE VERIFICATION</span>
    </div>
    """)

    # HERO AND QUICK VERIFICATION
    hero, quick = st.columns([2.25, 0.9], gap="medium")

    with hero:
        st.html("""
        <div class="cc-hero">
            <div class="cc-copy">
                <div class="cc-kicker">
                     SECURE  TRANSPARENT  TAMPER-PROOF
                </div>

                <h1 class="cc-heading">
                    Blockchain Based<br>
                    <span>Certificate Verification</span><br>
                    System
                </h1>

                <p class="cc-description">
                    Verify certificates instantly and securely
                    using blockchain technology  ensuring
                    authenticity, transparency and trust.
                </p>

                <div class="cc-hero-button">
                    🕒 Verify Certificate →
                </div>
            </div>

            <div class="cc-art">
                <div class="cc-shield"></div>
                <div class="cc-document">
                    <h3> CERTIFICATE</h3>
                    <p>Verified Digital Document</p>
                    <div class="cc-seal"></div>
                    <b style="color:#07864e;font-size:11px;">
                        “ BLOCKCHAIN VERIFIED
                    </b>
                </div>
            </div>
        </div>
        """)

    with quick:
        st.html("""
        <div class="cc-quick-head">
             &nbsp; Quick Verification
        </div>
        <div class="cc-quick-body">
            <div class="cc-qr-icon"></div>
            <h3>Scan QR Code or<br>Enter Certificate ID</h3>
        </div>
        """)

        quick_id = st.text_input(
            "Certificate ID",
            placeholder="e.g. CERT-1001",
            key="home_verify_id",
            label_visibility="collapsed"
        )

        if st.button(
            " Verify Certificate",
            key="home_verify_button",
            use_container_width=True
        ):
            if quick_id.strip():
                st.query_params["certificate_id"] = quick_id.strip().upper()
                st.rerun()
            else:
                st.warning("Please enter a Certificate ID.")

    # FEATURES
    st.html("""
    <h2 class="cc-section-title"> Why Choose CertiChain?</h2>
    """)

    features = [
        ("🔒", "Tamper-Proof",
         "Certificate hashes stored on blockchain."),
        ("⚡", "Instant Verification",
         "Verify certificates in seconds."),
        ("🔍", "Transparent",
         "Open and verifiable certificate records."),
        ("🤝", "Builds Trust",
         "Reliable and secure verification system.")
    ]

    cols = st.columns(4, gap="medium")

    for col, feature in zip(cols, features):
        with col:
            st.html(f"""
            <div class="cc-feature">
                <div class="cc-feature-icon">{feature[0]}</div>
                <h3>{feature[1]}</h3>
                <p>{feature[2]}</p>
            </div>
            """)

    # HOW IT WORKS
    st.html("""
    <div class="cc-work">
        <h3>How CertiChain Works</h3>
        <div class="cc-work-flow">
            <div class="cc-step">
                <div class="cc-step-number">1</div>
                 Register
                <p>Add certificate details</p>
            </div>

            <span class="cc-arrow"></span>

            <div class="cc-step">
                <div class="cc-step-number">2</div>
                 Secure
                <p>Store hash on blockchain</p>
            </div>

            <span class="cc-arrow"></span>

            <div class="cc-step">
                <div class="cc-step-number">3</div>
                 Verify
                <p>Check authenticity</p>
            </div>
        </div>
    </div>
    """)

    st.markdown("---")
    st.caption("CertiChain | Secure  Transparent  Trustworthy")

    # ---------------- ADMIN DASHBOARD ----------------
elif page == "Admin Dashboard":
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
        st.error(" Blockchain Disconnected")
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

# ---------------- REGISTER CERTIFICATE ----------------

elif page == "Register Certificate":
    if not st.session_state.admin_logged_in:
        admin_login()
        st.stop()

    st.title("Register Certificate")

    st.write(
        "Enter the certificate details to register a new certificate."
    )

    with st.form("certificate_form"):

        student_name = st.text_input("Student Name")

        institution = st.text_input("Institution Name")

        course = st.text_input("Course / Degree")

        certificate_type = st.selectbox(
            "Certificate Type",
            [
                "Degree Certificate",
                "Diploma Certificate",
                "Course Completion Certificate",
                "Marks Card",
                "Other"
            ]
        )
        certificate_template = st.selectbox(
    "Choose Certificate Design",
    [
        "Design 1 - Floral Lavender",
        "Design 2 - Royal Navy and Gold"
    ]
)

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
                qr_url = f" https://interpreted-housewares-athletes-convinced.trycloudflare.com/?certificate_id={certificate_id}"
                qr = qrcode.make(qr_url)

                qr_image = BytesIO()
                qr.save(qr_image, format="PNG")

                st.session_state.qr_image = qr_image.getvalue()
                st.session_state.qr_certificate_id = certificate_id

                st.image(qr_image.getvalue(), caption="Certificate QR Code")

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
                # ---------------- VERIFY CERTIFICATE ----------------

elif page == "Verify Certificate":

    st.title(" Verify Certificate")

    st.write(
        "Enter a certificate ID to check its authenticity."
    )

    certificate_id = st.text_input(
    "Enter Certificate ID",
    value=st.query_params.get("certificate_id", ""),
    placeholder="Example: CERT-1001"
)

    if st.button("Verify Certificate") or st.query_params.get("certificate_id"):

        certificate_id = certificate_id.strip().upper()

        if not certificate_id:

            st.warning("Please enter a Certificate ID.")

        elif database.get_certificate(certificate_id):

            certificate = database.get_certificate(certificate_id)

            # Recreate certificate data for hash verification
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

                st.success(" Certificate is VALID.")

                st.markdown("---")

                st.subheader("Certificate Details")

                st.write(
                    "**Student Name:**",
                    certificate["student_name"]
                )

                st.write(
                    "**Institution:**",
                    certificate["institution"]
                )

                st.write(
                    "**Course:**",
                    certificate["course"]
                )

                st.write(
                    "**Certificate Type:**",
                    certificate["certificate_type"]
                )

                st.write(
                    "**Issue Date:**",
                    certificate["issue_date"]
                )

                st.write("**Certificate Hash:**")

                st.code(certificate["certificate_hash"])

            else:

                st.error(
                     " Certificate verification failed. "
                    "The certificate data may have changed."
                )

        else:

            st.error("Certificate ID not found.")

# ---------------- END OF APPLICATION ----------------
