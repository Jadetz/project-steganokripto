from PIL import Image  # untuk buka dan manipulasi gambar
import struct  # untuk pack/unpack angka jadi bytes
import io  # untuk buka gambar dari bytes, bukan dari path file


def embed(image_bytes: bytes, payload: bytes) -> bytes:
    # buka gambar dari bytes dan pastikan formatnya RGB (3 channel per pixel)
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # ambil semua pixel sebagai list of tuples (R, G, B)
    pixels = list(img.getdata())

    # gabungkan: 4 byte pertama = panjang payload, sisanya = isi payload
    data = struct.pack('>I', len(payload)) + payload

    # ubah setiap byte menjadi 8 bit, dari MSB ke LSB
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    # cek apakah gambar cukup besar untuk menampung semua bit
    # setiap pixel punya 3 channel, jadi kapasitas = jumlah pixel x 3 bit
    if len(bits) > len(pixels) * 3:
        raise ValueError("Gambar terlalu kecil untuk menyimpan pesan ini")

    bit_index = 0
    new_pixels = []

    for pixel in pixels:
        r, g, b = pixel

        # ganti LSB channel R dengan bit berikutnya
        # (r & ~1) → set LSB ke 0, lalu | bit → set LSB ke nilai bit
        if bit_index < len(bits):
            r = (r & ~1) | bits[bit_index]; bit_index += 1

        # ganti LSB channel G
        if bit_index < len(bits):
            g = (g & ~1) | bits[bit_index]; bit_index += 1

        # ganti LSB channel B
        if bit_index < len(bits):
            b = (b & ~1) | bits[bit_index]; bit_index += 1

        new_pixels.append((r, g, b))

    # masukkan kembali pixel yang sudah dimodifikasi ke gambar
    img.putdata(new_pixels)

    # simpan gambar ke memory (bukan ke file), format PNG agar tidak lossy
    output = io.BytesIO()
    img.save(output, format="PNG")

    # kembalikan hasil sebagai bytes
    return output.getvalue()


def extract(image_bytes: bytes) -> bytes:
    # buka stego-image dan pastikan formatnya RGB
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    pixels = list(img.getdata())

    # kumpulkan LSB dari setiap channel setiap pixel
    bits = []
    for pixel in pixels:
        for channel in pixel:
            bits.append(channel & 1)  # ambil bit paling kanan (LSB)

    # 32 bit pertama = panjang payload (4 byte big-endian)
    length_bits = bits[:32]
    length = 0
    for bit in length_bits:
        length = (length << 1) | bit  # susun bit jadi angka integer

    # ambil bit sebanyak panjang payload x 8
    payload_bits = bits[32:32 + length * 8]

    # susun bit-bit itu kembali menjadi bytes
    payload = bytearray()
    for i in range(0, len(payload_bits), 8):
        byte = 0
        for bit in payload_bits[i:i + 8]:
            byte = (byte << 1) | bit  # susun 8 bit jadi 1 byte
        payload.append(byte)

    return bytes(payload)
