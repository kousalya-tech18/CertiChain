import streamlit as st
import hashlib
import json
from datetime import date
import database
# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="CertiChain",
    page_icon="🔐",
    layout="wide"
)
database.create_table()

# ---------------- CUSTOM CSS ----------------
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
    color: #12372A !important;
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


# ---------------- SIDEBAR NAVIGATION ----------------

st.sidebar.title("🔐 CertiChain")
st.sidebar.caption("Certificate Verification System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Admin Dashboard",
        "Register Certificate",
        "Verify Certificate"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "Secure certificate verification using blockchain technology."
)

# ---------------- HOME PAGE ----------------

if page == "Home":

    st.markdown("""
    <div class="cert-hero">
        <h1>CertiChain</h1>
        <h3>Trust Every Certificate.</h3>
        <p>
            A secure and transparent platform for
            certificate registration and verification.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Welcome to CertiChain")

    st.write(
        "CertiChain helps institutions register certificates "
        "and allows users to verify their authenticity."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Registered Certificates",
            len(database.get_all_certificates())
        )

    with col2:
        st.metric(
            "Verification System",
            "Available"
        )

    with col3:
        st.metric(
            "Security",
            "SHA-256"
        )

    st.markdown("---")

    st.subheader("How CertiChain Works")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("### 📝 Register")
        st.write("Institutions register certificate details.")

    with c2:
        st.markdown("### 🔐 Secure")
        st.write("A unique hash is generated for each certificate.")

    with c3:
        st.markdown("### ✅ Verify")
        st.write("Users check whether a certificate is authentic.")

    st.markdown("---")

    st.markdown(
        '<div class="cert-note">'
        'Note: This is the frontend prototype. '
        'Blockchain integration will be added in a later stage.'
        '</div>',
        unsafe_allow_html=True
    )
    # ---------------- ADMIN DASHBOARD ----------------

elif page == "Admin Dashboard":

    st.title("📊 Admin Dashboard")
    st.write("View all registered certificates.")

    total = len(database.get_all_certificates())

    st.metric("Total Certificates", total)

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
                st.write("**Certificate Hash:**")

                st.code(cert["certificate_hash"])

# ---------------- REGISTER CERTIFICATE ----------------

elif page == "Register Certificate":

    st.title("📝 Register Certificate")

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

                database.save_certificate(certificate_data)

                st.success("Certificate registered successfully!")

                st.write("**Certificate ID:**")
                st.code(certificate_id)

                st.write("**Certificate Hash:**")
                st.code(certificate_hash)

                st.info(
                    "Save the Certificate ID. You will need it "
                    "to verify this certificate."
                )
                # ---------------- VERIFY CERTIFICATE ----------------

elif page == "Verify Certificate":

    st.title("🔍 Verify Certificate")

    st.write(
        "Enter a certificate ID to check its authenticity."
    )

    certificate_id = st.text_input(
        "Enter Certificate ID",
        placeholder="Example: CERT-1001"
    )

    if st.button("Verify Certificate"):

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

            if current_hash == certificate["certificate_hash"]:

                st.success("✅ Certificate is VALID.")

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
                    "❌ Certificate verification failed. "
                    "The certificate data may have changed."
                )

        else:

            st.error("❌ Certificate ID not found.")

# ---------------- END OF APPLICATION ----------------