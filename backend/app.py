import os  # baca environment variable untuk konfigurasi production
from flask import Flask, request, jsonify, send_file  # komponen utama Flask
from flask_cors import CORS  # izinkan request dari frontend (beda origin)
import io  # untuk kirim file sebagai bytes tanpa simpan ke disk

# import fungsi dari modul yang sudah kita buat
from crypto import encrypt_message, decrypt_message, generate_rsa_keys
from steganography import embed, extract

# ALLOWED_ORIGIN diisi lewat env var di production (contoh: https://stegano.app)
# default localhost supaya dev experience tidak berubah
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "http://localhost:5173")
DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"

app = Flask(__name__)
CORS(app, origins=[ALLOWED_ORIGIN])  # batasi CORS hanya ke origin frontend

# batasi ukuran upload (10 MB) supaya endpoint encode/decode tidak jadi vektor DoS
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# generate RSA key saat pertama kali app dijalankan (jika belum ada)
generate_rsa_keys()

ALLOWED_EXTENSIONS = {"png", "bmp"}


def is_allowed_image(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/api/encode", methods=["POST"])
def encode():
    # ambil gambar dan pesan dari form data yang dikirim frontend
    image_file = request.files.get("image")
    message = request.form.get("message")

    # validasi: pastikan keduanya ada
    if not image_file or not message:
        return jsonify({"error": "Gambar dan pesan wajib diisi"}), 400

    if not is_allowed_image(image_file.filename):
        return jsonify({"error": "Format gambar harus PNG atau BMP"}), 400

    # baca gambar sebagai bytes
    image_bytes = image_file.read()

    # enkripsi pesan → dapat ciphertext, encrypted_aes_key, dan iv
    encrypted = encrypt_message(message)

    # gabungkan ketiga komponen jadi satu payload untuk disisipkan ke gambar
    # format: [2 byte panjang encrypted_aes_key] + [encrypted_aes_key] +
    #         [16 byte iv] + [ciphertext]
    enc_key = encrypted["encrypted_aes_key"]
    iv = encrypted["iv"]
    ciphertext = encrypted["ciphertext"]

    # pack panjang enc_key ke 2 byte agar bisa dibaca saat extract
    payload = (
        len(enc_key).to_bytes(2, "big") +  # 2 byte = panjang encrypted_aes_key
        enc_key +                           # encrypted AES key (256 byte untuk RSA-2048)
        iv +                                # IV tetap 16 byte
        ciphertext                          # ciphertext (panjang bervariasi)
    )

    # sisipkan payload ke gambar menggunakan LSB steganografi
    stego_image_bytes = embed(image_bytes, payload)

    # kirim stego-image ke frontend sebagai file PNG yang bisa didownload
    return send_file(
        io.BytesIO(stego_image_bytes),
        mimetype="image/png",
        as_attachment=True,
        download_name="stego_image.png"
    )


@app.route("/api/decode", methods=["POST"])
def decode():
    # ambil stego-image dari form data
    image_file = request.files.get("image")

    if not image_file:
        return jsonify({"error": "Gambar wajib diupload"}), 400

    if not is_allowed_image(image_file.filename):
        return jsonify({"error": "Format gambar harus PNG atau BMP"}), 400

    image_bytes = image_file.read()

    # ekstrak payload dari stego-image
    payload = extract(image_bytes)

    # parse payload kembali ke 3 komponen
    # 2 byte pertama = panjang encrypted_aes_key
    enc_key_len = int.from_bytes(payload[:2], "big")

    # potong payload sesuai panjang masing-masing komponen
    enc_key = payload[2:2 + enc_key_len]
    iv = payload[2 + enc_key_len:2 + enc_key_len + 16]
    ciphertext = payload[2 + enc_key_len + 16:]

    # dekripsi pesan menggunakan komponen yang sudah diparsing
    # kalau server sempat restart TANPA RSA_PRIVATE_KEY_B64 di-set, key baru
    # tidak akan cocok dengan enc_key lama → RSA/unpad gagal di sini.
    try:
        plaintext = decrypt_message(ciphertext, enc_key, iv)
    except (ValueError, IndexError):
        return jsonify({
            "error": "Gagal mendekripsi. Kunci server sudah berubah (expired) "
                     "atau gambar ini bukan stego-image yang valid."
        }), 400

    # kirim pesan yang sudah didekripsi ke frontend
    return jsonify({"message": plaintext})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=DEBUG)

