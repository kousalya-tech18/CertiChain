
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

contract CertificateVerification {

    address public owner;

    mapping(string => string) private certificateHashes;
    mapping(string => bool) private certificateExists;

    event CertificateRegistered(
        string certificateId,
        string certificateHash
    );

    constructor() {
        owner = msg.sender;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can register");
        _;
    }

    function registerCertificate(
        string memory certificateId,
        string memory certificateHash
    ) public onlyOwner {

        require(bytes(certificateId).length > 0, "Invalid certificate ID");
        require(bytes(certificateHash).length == 64, "Invalid hash");
        require(!certificateExists[certificateId], "Already registered");

        certificateHashes[certificateId] = certificateHash;
        certificateExists[certificateId] = true;

        emit CertificateRegistered(certificateId, certificateHash);
    }

    function verifyCertificate(
        string memory certificateId,
        string memory certificateHash
    ) public view returns (bool) {

        if (!certificateExists[certificateId]) {
            return false;
        }

        return keccak256(bytes(certificateHashes[certificateId])) ==
               keccak256(bytes(certificateHash));
    }

    function getCertificateHash(
        string memory certificateId
    ) public view returns (string memory) {

        require(certificateExists[certificateId], "Certificate not found");

        return certificateHashes[certificateId];
    }
}
