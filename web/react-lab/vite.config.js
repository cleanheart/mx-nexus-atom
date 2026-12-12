import {defineConfig} from"vite";
export default defineConfig({
 base:"./",
 server:{
  host:"127.0.0.1",
  proxy:{"/api":{target:"http://127.0.0.1:8787",changeOrigin:false}}
 },
 build:{target:"es2020",outDir:"dist",assetsDir:"assets",sourcemap:false},
});
