const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5001";

const imageInput = document.getElementById("carrier-image");
const messageInput = document.getElementById("secret-message");
const btnEncode = document.getElementById("btn-encode");
const result = document.getElementById("result-encode");

btnEncode.addEventListener("click", async () => {
  const image = imageInput.files[0];
  const message = messageInput.value.trim();

  if (!image) {
    Swal.fire({
      icon: "warning",
      title: "Gambar belum dipilih",
      text: "Tolong pilih gambar sebagai PNG/BMP sebagai carrier",
    });
    return;
  }
  if (!message) {
    Swal.fire({
      icon: "warning",
      title: "Pesan kosong",
      text: "Tolong masukkan pesan rahasia kamu",
    });
    return;
  }

  const formData = new FormData();
  formData.append("image", image);
  formData.append("message", message);

  btnEncode.disabled = true;
  btnEncode.textContent = "Menyembunyikan...";

  try {
    const res = await fetch(`${API_URL}/api/encode`, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(
        err.error || "Terjadi kesalahan saat menyembunyikan pesan.",
      );
    }

    // proses muncul link downlaod
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    result.classList.remove("hidden");
    result.innerHTML = `
      <p class="font-semibold mb-3">Pesan berhasil disembunyikan!</p>
      <a href="${url}" download="stego_image.png"
        class="inline-block px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-lg transition-colors">
         Download Stego Image
      </a>
    `;
  } catch (err) {
    result.classList.remove("hidden");
    result.classList.replace("bg-green-50", "bg-red-50");
    result.classList.replace("text-green-700", "text-red-700");
    result.textContent = `Error: ${err.message}`;
  } finally {
    btnEncode.disabled = false;
    btnEncode.textContent = "Sembunyikan Pesan";
  }
});
