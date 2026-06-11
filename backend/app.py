from flask import Flask, request, jsonify, send_file  # komponen utama Flask
from flask_cors import CORS  # izinkan request dari frontend (beda origin)
import io  # untuk kirim file sebagai bytes tanpa simpan ke disk

# import fungsi dari modul yang sudah kita buat
from crypto import encrypt_message, decrypt_message, generate_rsa_keys
from steganography import embed, extract

app = Flask(__name__)
CORS(app)  # aktifkan CORS agar frontend bisa akses API ini

# generate RSA key saat pertama kali app dijalankan (jika belum ada)
generate_rsa_keys()


@app.route("/api/encode", methods=["POST"])
def encode():
    # ambil gambar dan pesan dari form data yang dikirim frontend
    image_file = request.files.get("image")
    message = request.form.get("message")

    # validasi: pastikan keduanya ada
    if not image_file or not message:
        return jsonify({"error": "Gambar dan pesan wajib diisi"}), 400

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
    plaintext = decrypt_message(ciphertext, enc_key, iv)

    # kirim pesan yang sudah didekripsi ke frontend
    return jsonify({"message": plaintext})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
