# ============================================================
# crypto.py — Lapisan Kriptografi (Hybrid Encryption)
# Menggunakan AES-256-CBC untuk enkripsi pesan
# dan RSA-2048 untuk enkripsi kunci AES
# ============================================================

# os: untuk generate byte acak dan operasi path file
import os

# RSA: algoritma kriptografi asimetris (public/private key)
from Crypto.PublicKey import RSA

# AES: enkripsi simetris cepat | PKCS1_OAEP: padding aman untuk RSA
from Crypto.Cipher import AES, PKCS1_OAEP

# pad/unpad: memastikan panjang data kelipatan 16 byte (syarat AES-CBC)
from Crypto.Util.Padding import pad, unpad

# ── Path ke folder dan file kunci RSA ──────────────────────
# __file__ = lokasi file crypto.py ini berada
KEYS_DIR = os.path.join(os.path.dirname(__file__), "keys")
PRIVATE_KEY_PATH = os.path.join(KEYS_DIR, "private.pem")
PUBLIC_KEY_PATH = os.path.join(KEYS_DIR, "public.pem")


def generate_rsa_keys():
    # Buat folder keys/ kalau belum ada (exist_ok=True agar tidak error jika sudah ada)
    os.makedirs(KEYS_DIR, exist_ok=True)

    # Generate sepasang kunci RSA 2048-bit
    key = RSA.generate(2048)

    # Simpan private key — dipakai untuk DEKRIPSI
    with open(PRIVATE_KEY_PATH, "wb") as f:
        f.write(key.export_key())

    # Simpan public key — dipakai untuk ENKRIPSI
    with open(PUBLIC_KEY_PATH, "wb") as f:
        f.write(key.publickey().export_key())


def load_public_key():
    # Baca public key dari file dan return sebagai objek RSA
    with open(PUBLIC_KEY_PATH, "rb") as f:
        return RSA.import_key(f.read())


def load_private_key():
    # Baca private key dari file dan return sebagai objek RSA
    with open(PRIVATE_KEY_PATH, "rb") as f:
        return RSA.import_key(f.read())


def encrypt_message(plaintext: str) -> dict:
    # Generate AES key acak 32 byte (256-bit) — baru setiap kali dipanggil
    aes_key = os.urandom(32)

    # Generate IV acak 16 byte — baru setiap sesi, mencegah pola enkripsi berulang
    iv = os.urandom(16)

    # Enkripsi pesan dengan AES-256-CBC
    # encode("utf-8") → ubah string ke bytes
    # pad() → tambah padding agar panjang data kelipatan 16
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    ciphertext = cipher_aes.encrypt(pad(plaintext.encode("utf-8"), AES.block_size))

    # Enkripsi aes_key menggunakan RSA public key + OAEP padding
    # Kenapa tidak enkripsi pesan langsung pakai RSA?
    # → RSA lambat dan ada batas ukuran data yang bisa dienkripsi (~245 byte)
    cipher_rsa = PKCS1_OAEP.new(load_public_key())
    encrypted_aes_key = cipher_rsa.encrypt(aes_key)

    # Return 3 komponen — semua dibutuhkan saat dekripsi
    return {
        "ciphertext": ciphertext,               # pesan yang sudah dienkripsi AES
        "encrypted_aes_key": encrypted_aes_key, # kunci AES yang sudah dienkripsi RSA
        "iv": iv,                               # vektor inisialisasi AES
    }


def decrypt_message(ciphertext: bytes, encrypted_aes_key: bytes, iv: bytes) -> str:
    # Pulihkan aes_key dengan mendekripsi menggunakan RSA private key
    cipher_rsa = PKCS1_OAEP.new(load_private_key())
    aes_key = cipher_rsa.decrypt(encrypted_aes_key)

    # Dekripsi pesan menggunakan aes_key + iv yang sudah dipulihkan
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)

    # unpad() → buang padding yang ditambahkan saat enkripsi
    plaintext = unpad(cipher_aes.decrypt(ciphertext), AES.block_size)

    # Kembalikan sebagai string UTF-8
    return plaintext.decode("utf-8")
