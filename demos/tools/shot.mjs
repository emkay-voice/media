// Boots Emkay with given Chrome flags and takes a screenshot: node shot.mjs <port> <out.png> [flags...]
import { spawn } from "child_process";
import fs from "fs";
const [port, outfile, ...flags] = process.argv.slice(2);
const chrome = spawn(process.env.CHROME, [`--remote-debugging-port=${port}`, `--user-data-dir=/tmp/emkay-shot-${port}`,
  "--window-size=430,860", "--autoplay-policy=no-user-gesture-required", "--no-first-run", "--lang=en-US", ...flags, "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 150 && !target; i++) { await sleep(200); try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch {} }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pending = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { pending.get(m.id)?.(m); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async (expression) => (await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true })).result?.result?.value;
await send("Page.navigate", { url: "https://app.emkay.ai/" });
for (let i = 0; i < 400; i++) { if (await js(`!!document.getElementById("start") && !document.getElementById("start").hidden`)) break; await sleep(500); }
await js(`document.getElementById("start").click(); true`);
await sleep(20000);
const r = await send("Page.captureScreenshot", { format: "png" });
fs.writeFileSync(outfile, Buffer.from(r.result.data, "base64"));
console.log("ok", outfile, await js(`JSON.stringify([innerWidth, innerHeight, devicePixelRatio])`));
chrome.kill(); process.exit(0);
