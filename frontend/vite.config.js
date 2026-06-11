import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";
import { resolve } from "path";
export default defineConfig({
  plugins: [tailwindcss()],
  build: {
    rollupOptions: {
      input: {
        main: resolve(__dirname, "index.html"),
        encode: resolve(__dirname, "encode.html"),
        decode: resolve(__dirname, "decode.html"),
      },
    },
  },
});
