import { buildModule } from "@nomicfoundation/ignition-core";

const CertificateVerificationModule = buildModule(
  "CertificateVerificationModule",
  (m) => {
    const certificateVerification = m.contract("CertificateVerification");

    return { certificateVerification };
  }
);

export default CertificateVerificationModule;