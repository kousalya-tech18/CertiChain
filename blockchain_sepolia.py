
import json
import os
from pathlib import Path
from web3 import Web3
from eth_account import Account


BASE_DIR = Path(__file__).parent

# Read secrets from Streamlit Cloud or local environment
def get_secret(name):
    try:
        import streamlit as st
        value = st.secrets.get(name)
        if value:
            return value
    except Exception:
        pass

    return os.environ.get(name)


# Sepolia network
RPC_URL = (
    get_secret("SEPOLIA_RPC_URL")
    or "https://ethereum-sepolia-rpc.publicnode.com"
)

w3 = Web3(Web3.HTTPProvider(RPC_URL))

# Deployed Sepolia contract
CONTRACT_ADDRESS = "0xC693DaF7eC53A4802b01dA1c8Cd44f113ddac0C1"

# Load contract ABI
ABI_PATH = BASE_DIR / "contract_abi.json"

with open(ABI_PATH, "r") as file:
    CONTRACT_ABI = json.load(file)

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=CONTRACT_ABI
)


# Load wallet private key without displaying it
PRIVATE_KEY = get_secret("SEPOLIA_PRIVATE_KEY")

if not PRIVATE_KEY:
    WALLET_PATH = BASE_DIR / ".streamlit" / "sepolia_wallet.txt"
    PRIVATE_KEY = WALLET_PATH.read_text().strip()

account = Account.from_key(PRIVATE_KEY)


def is_blockchain_connected():
    return w3.is_connected() and w3.eth.chain_id == 11155111


def register_certificate(certificate_id, certificate_hash):

    nonce = w3.eth.get_transaction_count(account.address)

    estimated_gas = contract.functions.registerCertificate(
        certificate_id,
        certificate_hash
    ).estimate_gas({"from": account.address})

    transaction = contract.functions.registerCertificate(
        certificate_id,
        certificate_hash
    ).build_transaction({
        "from": account.address,
        "nonce": nonce,
        "chainId": 11155111,
        "gas": int(estimated_gas * 1.2),
        "gasPrice": w3.eth.gas_price
    })

    signed_tx = w3.eth.account.sign_transaction(
        transaction,
        private_key=PRIVATE_KEY
    )

    tx_hash = w3.eth.send_raw_transaction(
        signed_tx.raw_transaction
    )

    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    if receipt.status != 1:
        raise Exception("Blockchain transaction failed")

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
