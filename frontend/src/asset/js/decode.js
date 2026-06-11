import "../../style.css";

const imageInput = document.getElementById("carrier-image");
const btnDecode = document.getElementById("btn-decode");
const result = document.getElementById("translated-text");

btnDecode.addEventListener("click", async () => {
  const image = imageInput.files[0];

  if (!image)
    return alert(
      "Tolong pilih gambar sebagai carrier untuk menyembunyikan pesan rahasia ",
    );

  const formData = new FormData();
  formData.append("image", image);
  btnDecode.disabled = true;
  btnDecode.textContent = "Mengekstrak";

  try {
    const res = await fetch("http://127.0.0.1:5001/api/decode", {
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
