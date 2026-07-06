const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5001";

const imageInput = document.getElementById("carrier-image");
const btnDecode = document.getElementById("btn-decode");
const result = document.getElementById("translated-text");

btnDecode.addEventListener("click", async () => {
  const image = imageInput.files[0];

  if (!image) {
    Swal.fire({
      icon: "warning",
      title: "Gambar belum dipilih",
      text: "Tolong pilih gambar sebagai PNG/BMP untuk didekripsi",
    });
    return;
  }

  const formData = new FormData();
  formData.append("image", image);
  btnDecode.disabled = true;
  btnDecode.textContent = "Mengekstrak";

  try {
    const res = await fetch(`${API_URL}/api/decode`, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || "Terjadi kesalahan");
    }

    const data = await res.json();
    result.innerHTML = `<p>${data.message}</p>`;
  } catch (err) {
    result.textContent = `Error: ${err.message}`;
  } finally {
    btnDecode.disabled = false;
    btnDecode.textContent = "Decrypt";
  }
});
