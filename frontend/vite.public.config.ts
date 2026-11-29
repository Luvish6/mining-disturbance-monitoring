import {defineConfig} from 'vite';
export default defineConfig({publicDir:'demo-data',build:{outDir:'dist-public',sourcemap:false,emptyOutDir:true},server:{host:'127.0.0.1'},preview:{host:'127.0.0.1'}});
