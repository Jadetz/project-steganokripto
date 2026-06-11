I'm building a secure image steganography web application using Python with the following tech stack and requirements:

## Project Overview

A web-based application that combines hybrid cryptography (AES-256 + RSA-2048) with LSB (Least Significant Bit) image steganography to provide double-layer security for hiding secret messages inside images.

## Core Features

1. **Hybrid Encryption**:
   - AES-256-CBC to encrypt the message
   - RSA-2048 to encrypt the AES key
   - IV (Initialization Vector) generated randomly per session

2. **LSB Steganography**:
   - Embed ciphertext into carrier image (PNG/BMP only)
   - Extract and decrypt hidden message from stego-image

3. **Web Interface**:
   - Upload carrier image
   - Input secret message
   - Download stego-image
   - Upload stego-image for decryption
   - Display decrypted message

## Tech Stack

- **Language**: Python
- **Web Framework**: Flask or FastAPI (recommend best option)
- **Cryptography**: PyCryptodome
- **Image Processing**: Pillow (PIL)
- **Frontend**: HTML, CSS, JS (simple and clean UI)

## Task

1. Initialize the project structure
2. Install all required dependencies
3. Create requirements.txt
4. Verify all imports are working correctly

## Project Structure Expected

## Backend

Breakdown Backend
crypto.py — Lapisan Kriptografi

Ini yang handle enkripsi dan dekripsi pesan. Alurnya pakai hybrid
encryption:

Pesan (plaintext)
↓ AES-256-CBC encrypt
Ciphertext

AES key (random 32 byte)
↓ RSA-2048 encrypt (pakai public key)
Encrypted AES key

Kenapa hybrid? RSA itu lambat dan ada batas ukuran data yang bisa
dienkripsi. Jadi AES yang enkripsi pesannya (cepat), RSA yang
enkripsi kunci AES-nya (aman).

---

steganography.py — Lapisan Steganografi

Ini yang sembunyikan dan ekstrak data dari gambar. Tekniknya LSB:

Setiap pixel punya 3 channel: R, G, B
Setiap channel = 1 byte = 8 bit

LSB = bit paling kanan (nilainya cuma 0 atau 1)
Mengganti LSB hampir gak kelihatan mata manusia

Struktur data yang disembunyikan:
[4 byte panjang payload] + [payload itu sendiri]

---

app.py — Jembatan Frontend ↔ Backend

Dua endpoint:

- POST /api/encode → terima gambar + pesan → enkripsi → embed →
  kirim stego image
- POST /api/decode → terima stego image → ekstrak → dekripsi → kirim pesan
