<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta
      name="viewport"
      content="width=device-width,
  initial-scale=1.0"
    />
    <title>Encode | SteganoKripto</title>
  </head>
  <body class="bg-gray-100 min-h-screen">
    <!-- Navbar start -->
    <nav class="px-6 py-4 bg-white border-b border-black">
      <div class="mx-auto flex items-center justify-between">
        <div class="flex items-center gap-3">
          <img src="/src/asset/logo.svg" alt="" class="w-6 h-6" />
          <h1 class="text-2xl font-bold text-gray-800">
            Stegano<span class="text-indigo-600">kripto</span>
          </h1>
        </div>
        <div class="flex items-center gap-4">
          <a
            href="/encode.html"
            class="text-gray-800 text-xl font-bold px-4 py-2 rounded-md bg-indigo-100 text-indigo-700"
            >Encode</a
          >
          <a
            href="/decode.html"
            class="text-gray-800 text-xl font-bold px-4 py-2 rounded-md hover:bg-indigo-700 hover:text-white transition-colors"
            >Decode</a
          >
          <div
            class="flex items-center gap-1.5 px-4 py-2 rounded-md bg-indigo-600 hover:bg-indigo-700 transition-colors"
          >
            <img src="/src/asset/credits-logo.svg" alt="" class="w-8 h-8" />
            <a href="#" class="text-white text-xl font-bold">Credits</a>
          </div>
        </div>
      </div>
    </nav>
    <!-- Navbar end -->

    <!-- Content -->
    <main class="max-w-3xl mx-auto px-6 py-10">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">Encode Message</h2>

      <!-- Upload Image -->
      <div class="mb-5">
        <label class="block text-gray-700 font-semibold mb-2"
          >Carrier Image (PNG/BMP)</label
        >
        <input
          type="file"
          id="carrier-image"
          accept=".png,.bmp"
          class="w-full border border-gray-300 rounded-lg px-4 py-2 bg-white text-gray-800"
        />
      </div>

      <!-- Secret Message -->
      <div class="mb-5">
        <label class="block text-gray-700 font-semibold mb-2"
          >Secret Message</label
        >
        <textarea
          id="secret-message"
          rows="4"
          placeholder="Type your secret message here..."
          class="w-full border border-gray-300 rounded-lg px-4 py-3 text-gray-800 resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500"
        ></textarea>
      </div>

      <!-- Submit Button -->
      <button
        id="btn-encode"
        class="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-lg transition-colors"
      >
        Encrypt & Embed
      </button>

      <!-- Result -->
      <div
        id="result-encode"
        class="hidden mt-6 p-4 bg-green-50 border border-green-300 rounded-lg text-green-700"
      >
        <!-- download link muncul di sini

-->

</div>
</main>

    <script type="module" src="/src/asset/js/encode.js"></script>

  </body>
</html>

import "../../style.css";

const imageInput = document.getElementById("carrier-image");
const messageInput = document.getElementById("secret-message");
const btnEncode = document.getElementById("btn-encode");
const result = document.getElementById("result-encode");

btnEncode.addEventListener("click", async () => {
const image = imageInput.files[0];
const message = messageInput.value.trim();

if (!image) return alert("Please select a carrier image.");
if (!message) return alert("Please enter a secret message.");

const formData = new FormData();
formData.append("image", image);
formData.append("message", message);

btnEncode.disabled = true;
btnEncode.textContent = "Processing...";

try {
const res = await fetch("http://127.0.0.1:5000/api/encode", {
method: "POST",
body: formData,
});

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || "Encoding failed.");
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    result.classList.remove("hidden");
    result.innerHTML = `
      Encoding successful!
      <a href="${url}" download="stego.png"
        class="underline font-bold ml-2">Download Stego Image</a>
    `;

} catch (err) {
result.classList.remove("hidden");
result.classList.replace("bg-green-50", "bg-red-50");
result.classList.replace("border-green-300", "border-red-300");
result.classList.replace("text-green-700", "text-red-700");
result.textContent = `Error: ${err.message}`;
} finally {
btnEncode.disabled = false;
btnEncode.textContent = "Encrypt & Embed";
}
});
