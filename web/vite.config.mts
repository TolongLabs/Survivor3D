import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";

// The browser shares the classic assets; the rest of the checkout stays private.
const served = ["./", "../assets/", "../node_modules/"].map((path) =>
  fileURLToPath(new URL(path, import.meta.url)),
);
export default defineConfig({
  optimizeDeps: {
    include: ["three", "three/addons/utils/BufferGeometryUtils.js"],
  },
  server: { fs: { allow: served } },
});
