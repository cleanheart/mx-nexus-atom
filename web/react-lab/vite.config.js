import {defineConfig} from "vite";
import {resolve} from "node:path";
export default defineConfig({
 base:"./",
 build:{target:"es2020",outDir:"dist",assetsDir:"assets",sourcemap:false,
  rollupOptions:{input:{main:resolve(import.meta.dirname,"index.html"),education:resolve(import.meta.dirname,"education.html")}}},
});
