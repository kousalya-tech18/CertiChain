import json
from pathlib import Path
from web3 import Web3

BASE_DIR = Path(__file__).parent

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

CONTRACT_ADDRESS = "0x254dffcd3277C0b1660F6d42EFbB754edaBAbC2B"

ABI_PATH = (
    BASE_DIR
    / "artifacts"
    / "contracts"
    / "Counter.sol"
    / "CertificateVerification.json"
)

with open(ABI_PATH, "r") as file:
    contract_data = json.load(file)

CONTRACT_ABI = contract_data["abi"]

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=CONTRACT_ABI
)

def is_blockchain_connected():
    return w3.is_connected()

def register_certificate(certificate_id, certificate_hash):
    account = w3.eth.accounts[0]

    transaction = contract.functions.registerCertificate(
        certificate_id,
        certificate_hash
    ).transact({"from": account})

    receipt = w3.eth.wait_for_transaction_receipt(transaction)
    return receipt.transactionHash.hex()

def verify_certificate(certificate_id, certificate_hash):
    return contract.functions.verifyCertificate(
        certificate_id,
        certificate_hash
    ).call()

def get_certificate_hash(certificate_id):
    return contract.functions.getCertificateHash(
        certificate_id
    ).call()
