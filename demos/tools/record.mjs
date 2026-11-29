// Records Emkay being asked to sing: screen (CDP screencast) + sound (PipeWire monitor).
//   CHROME=... node record.mjs [url]
import { spawn, execSync } from "child_process";
import fs from "fs";

const url = process.argv[2] || "https://app.emkay.ai/";
const out = new URL(".", import.meta.url).pathname;
const port = 9377;
fs.rmSync(out + "frames", { recursive: true, force: true });
fs.mkdirSync(out + "frames");
const chrome = spawn(process.env.CHROME, [
  "--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=/tmp/emkay-chrome-video-${Date.now()}`,
  "--window-size=500,900", "--autoplay-policy=no-user-gesture-required", "--no-first-run",
  "--disable-gpu", "--lang=en-US", "--accept-lang=en-US", "about:blank"], { stdio: "ignore", env: { ...process.env, LANG: "en_US.UTF-8", LANGUAGE: "en_US:en" } });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const t0 = Date.now();
const log = (m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(1)}s] ${m}`);
const marks = {};
const ready = { skill: false, midi: false };

let target;
for (let i = 0; i < 150 && !target; i++) {
  await sleep(200);
  try {
    target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json())
      .find((t) => t.type === "page" && t.url.startsWith("about:blank"));
  } catch {}
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0, recording = false, nframe = 0;
const frames = [];
const pending = new Map();
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id) { pending.get(m.id)?.(m); pending.delete(m.id); }
  if (m.method === "Page.screencastFrame") {
    ws.send(JSON.stringify({ id: ++id, method: "Page.screencastFrameAck", params: { sessionId: m.params.sessionId } }));
    if (recording) {
      const f = `frames/${String(nframe++).padStart(6, "0")}.jpg`;
      fs.writeFileSync(out + f, Buffer.from(m.params.data, "base64"));
      frames.push([f, m.params.metadata.timestamp * 1000]);
    }
  }
  if (m.method === "Target.attachedToTarget" && m.params.targetInfo.type === "worker") {
    ws.send(JSON.stringify({ id: ++id, method: "Runtime.enable", sessionId: m.params.sessionId }));
    ws.send(JSON.stringify({ id: ++id, method: "Runtime.runIfWaitingForDebugger", sessionId: m.params.sessionId }));
  }
  if (m.method === "Runtime.consoleAPICalled") {
    const text = m.params.args.map((a) => a.value ?? a.description ?? "").join(" ");
    if (/Skill ovos-skill-karaoke\S* loaded successfully/.test(text)) ready.skill = true;
    if (/PHAL plugin ovos-phal-plugin-midi started/.test(text)) ready.midi = true;
    if (/karaoke|midi|Traceback|ERROR/.test(text)) log(`  console: ${text.slice(0, 300)}`);
  }
};
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
async function js(expression) {
  const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description;
}
async function until(expression, seconds, what) {
  for (let i = 0; i < seconds * 2; i++) { if (await js(expression)) return; await sleep(500); }
  throw new Error(`timed out waiting for ${what}`);
}
const emit = (type, data = {}) =>
  js(`window.emkay.call("core_send", {raw: JSON.stringify(${JSON.stringify({ type, data, context: {} })})}); true`);
const say = (text) => js(`window.emkay.call("say", {text: ${JSON.stringify(text)}}); true`);
const spoken = () => js(`window.__bus.filter((t) => /speak:/.test(t)).length`);

let rec;
try {
  await send("Runtime.enable");
  await send("Page.enable");
  await send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: false, flatten: true });
  await send("Page.navigate", { url });
  await until(`!!document.getElementById("start") && !document.getElementById("start").hidden`, 400, "OVOS boot");
  await js(`document.getElementById("start").click(); true`);
  await sleep(8000);
  await js(`window.__bus = []; window.emkayVisage2.subscribe("core", (raw) => {
    try { const m = JSON.parse(raw); window.__all = (window.__all || []).concat([m.type]).slice(-200); if (/^(ovos\\.utterance\\.speak|speak|ovos\\.common_play\\.play|ovos\\.midi\\.(play|status)|ovos\\.pip\\.install|ovos\\.karaoke|ovos\\.audio\\.browser\\.play)/.test(m.type)) window.__bus.push(m.type + (/speak$/.test(m.type) ? ":" + m.data.utterance : "")); } catch {} }); true`);
  log("installing ovos-skill-karaoke");
  await emit("ovos.pip.install", { packages: ["git+https://github.com/emkay-voice/ovos-skill-karaoke@v0.1.0a3"] });
  await until(`window.__bus.some((t) => /ovos\\.pip\\.install\\.(complete|failed)/.test(t))`, 400, "the install");
  log(`install: ${await js(`window.__bus.filter((t) => t.startsWith("ovos.pip")).join(" ")`)}`);
  for (let i = 0; i < 600 && !(ready.skill && ready.midi); i++) await sleep(500);   // the skill and its band load
  log(`ready: ${JSON.stringify(ready)}`);
  await sleep(8000);

  // sound: what the default output plays
  const sink = execSync("pactl get-default-sink").toString().trim();
  rec = spawn("parec", ["-d", `${sink}.monitor`, "--format=s16le", "--rate=48000", "--channels=2",
    "--file-format=wav", out + "audio.wav"], { stdio: "ignore" });
  marks.audio = Date.now();
  recording = true;
  (async () => {
    while (recording) {
      const t = Date.now();
      const r = await send("Page.captureScreenshot", { format: "jpeg", quality: 85 });
      if (r.result?.data && recording) {
        const f = `frames/${String(nframe++).padStart(6, "0")}.jpg`;
        fs.writeFileSync(out + f, Buffer.from(r.result.data, "base64"));
        frames.push([f, t]);
      }
      await sleep(Math.max(0, 80 - (Date.now() - t)));
    }
  })();
  await sleep(2000);

  let n = await spoken();
  log("> can you sing a song?");
  await say("can you sing a song?");
  await until(`window.__bus.filter((t) => /speak:/.test(t)).length > ${n}`, 60, "the shy answer");
  log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).pop()`)}`);
  await sleep(4500);
  n = await spoken();
  log("> come on");
  await say("come on");
  await until(`window.__bus.filter((t) => /speak:/.test(t)).length > ${n}`, 60, "okay then");
  log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).slice(${n}).join(" | ")`)}`);
  await sleep(6000);
  marks.wait_from = Date.now();
  await until(`window.__bus.some((t) => /^ovos\\.midi\\.play$/.test(t))`, 600, "the song");
  marks.wait_to = Date.now();
  log(`song starts (prepared in ${((marks.wait_to - marks.wait_from) / 1000).toFixed(0)}s)`);
  await until(`window.__bus.includes("ovos.karaoke.ended")`, 180, "the end of the song");
  await sleep(6000);
  log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).slice(-1).join("")`)}`);
  await sleep(2000);
} catch (e) {
  log(`FAILED: ${e.message}`);
  log(`bus: ${(await js(`(window.__bus || []).join(" ")`) || "").slice(0, 1500)}`);
  log(`all: ${(await js(`(window.__all || []).join(" ")`) || "").slice(-3000)}`);
} finally {
  marks.end = Date.now();
  recording = false;
  rec?.kill("SIGINT");
  fs.writeFileSync(out + "frames.json", JSON.stringify({ frames, marks }));
  log(`${frames.length} frames`);
  chrome.kill();
  process.exit(0);
}
