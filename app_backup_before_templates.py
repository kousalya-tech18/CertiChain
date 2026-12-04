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
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
def generate_certificate_pdf(certificate, qr_image_bytes):

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4

    pdf.setTitle("Certificate - " + certificate["certificate_id"])

    # Certificate border
    pdf.setLineWidth(3)
    pdf.rect(35, 35, width - 70, height - 70)

    # Certificate heading
    pdf.setFont("Helvetica-Bold", 25)
    pdf.drawCentredString(width / 2, height - 110, "CERTIFICATE")

    pdf.setFont("Helvetica", 13)
    pdf.drawCentredString(width / 2, height - 140, "OF ACHIEVEMENT")

    # Student details
    pdf.setFont("Helvetica", 12)

    y = height - 210

    details = [
        ("Certificate ID", certificate["certificate_id"]),
        ("Student Name", certificate["student_name"]),
        ("Institution", certificate["institution"]),
        ("Course", certificate["course"]),
        ("Certificate Type", certificate["certificate_type"]),
        ("Issue Date", certificate["issue_date"]),
        ("Certificate Hash", certificate["hash"])
    ]

    for label, value in details:
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(75, y, label + ":")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(200, y, str(value))
        y -= 30

    # Add QR code
    qr = ImageReader(BytesIO(qr_image_bytes))

    pdf.drawImage(
        qr,
        width / 2 - 55,
        85,
        width=110,
        height=110
    )

    pdf.setFont("Helvetica", 9)
    pdf.drawCentredString(
        width / 2,
        65,
        "Scan QR code to verify this certificate"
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
                qr_url = f"https://courtesy-indication-correlation-run.trycloudflare.com/?certificate_id={certificate_id}"
                qr = qrcode.make(qr_url)

                qr_image = BytesIO()
                qr.save(qr_image, format="PNG")

                st.session_state.qr_image = qr_image.getvalue()
                st.session_state.qr_certificate_id = certificate_id

                st.image(qr_image.getvalue(), caption="Certificate QR Code")

                st.session_state.certificate_pdf = generate_certificate_pdf(
                    certificate_data,
                    st.session_state.qr_image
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
