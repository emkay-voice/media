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
  "--disable-gpu", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", `--use-file-for-fake-audio-capture=${process.env.MIC || out + "silence.wav"}`, `--lang=${process.env.BLANG || "en-US"}`, `--accept-lang=${process.env.BLANG || "en-US"}`, "about:blank"], { stdio: "ignore", env: { ...process.env, LANG: (process.env.BLANG || "en-US").replace("-", "_") + ".UTF-8", LANGUAGE: (process.env.BLANG || "en-US").replace("-", "_") } });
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
    if (new RegExp(`Skill ${process.env.SKILL || "ovos-skill-karaoke"}\\S* loaded successfully`).test(text)) ready.skill = true;
    if (/PHAL plugin ovos-phal-plugin-midi started/.test(text)) ready.midi = true;
    if (/karaoke|jamband|midi|Traceback|ERROR|recording/.test(text)) log(`  console: ${text.slice(0, 300)}`);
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
    try { const m = JSON.parse(raw); window.__all = (window.__all || []).concat([m.type + (/utterance$/.test(m.type) ? \":\" + JSON.stringify(m.data.utterances) : \"\")]).slice(-400); if (/^(ovos\\.utterance\\.speak|speak|ovos\\.common_play\\.play|ovos\\.midi\\.(play|status|clip)|ovos\\.pip\\.install|ovos\\.karaoke|ovos\\.audio\\.browser\\.play)/.test(m.type)) window.__bus.push(m.type + (/speak$/.test(m.type) ? ":" + m.data.utterance : "") + (/clip/.test(m.type) ? ":" + JSON.stringify(m.data).slice(0, 200) : "")); } catch {} }); true`);
  log("installing ovos-skill-karaoke");
  await emit("ovos.pip.install", { packages: [process.env.PACKAGE || "git+https://github.com/emkay-voice/ovos-skill-karaoke@v0.1.0a4"] });
  await until(`window.__bus.some((t) => /ovos\\.pip\\.install\\.(complete|failed)/.test(t))`, 400, "the install");
  log(`install: ${await js(`window.__bus.filter((t) => t.startsWith("ovos.pip")).join(" ")`)}`);
  for (let i = 0; i < 600 && !(ready.skill && ready.midi); i++) await sleep(500);   // the skill and its band load
  log(`ready: ${JSON.stringify(ready)}`);
  // the voice and the ears ready, so nothing is said with the fallback voice (espeak) while Piper loads
  const VOICES_READY = `import js
from ovos_config import Configuration
_c = Configuration()
_lang = _c.get("lang", "en-US")
_r = True
_t = _c.get("tts", {})
if _t.get("module") == "ovos-tts-plugin-piper-browser":
    from ovos_tts_plugin_piper_browser import voice_for
    _v = (_t.get("ovos-tts-plugin-piper-browser") or {}).get("voice") or voice_for(_lang)
    _r = _r and bool(await js.emkayPiper.ready(_v))
_s = _c.get("stt", {})
if _s.get("module") == "ovos-stt-plugin-whisper-browser":
    from ovos_stt_plugin_whisper_browser import model_for
    _m = (_s.get("ovos-stt-plugin-whisper-browser") or {}).get("model") or model_for(_lang.split("-")[0].lower())
    _r = _r and bool(await js.emkayWhisper.ready(_m))
str(_r)`;
  await until(`window.emkay.call("python_async", {code: ${JSON.stringify(VOICES_READY)}}).then((r) => r === "True", () => false)`,
    600, "Piper and Whisper");
  log("voices ready");
  await sleep(8000);

  // sound: what the default output plays
  const sink = execSync("pactl get-default-sink").toString().trim();
  rec = spawn("parec", ["-d", `${sink}.monitor`, "--format=s16le", "--rate=48000", "--channels=2",
    "--file-format=wav", out + "audio.wav"], { stdio: "ignore" });
  marks.audio = Date.now();
  recording = true;
  if (process.env.SCREENCAST) {   // frames as Chrome paints them, instead of asking for each (which waits while the page is busy)
    await send("Page.startScreencast", { format: "jpeg", quality: 80, everyNthFrame: 1 });
  } else (async () => {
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

  if (process.env.JAM) {
    const step = async (text, seconds) => {
      log(`> ${text}`);
      const n0 = await spoken();
      await say(text);
      await until(`window.__bus.filter((t) => /speak:/.test(t)).length > ${n0}`, 60, `an answer to "${text}"`);
      log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).pop()`)}`);
      await sleep(seconds * 1000);
    };
    const steps = process.env.STEPS ? JSON.parse(process.env.STEPS) : [["let's jam a blues in E", 3], ["drums", 6],
      ["and now a bass", 7], ["the whole band", 12], ["faster", 8], ["let's finish", 9]];
    const py = (code) => js(`window.emkay.call("${process.env.PY_ASYNC ? "python_async" : "python"}", {code: ${JSON.stringify(code)}})`);
    if (process.env.PRE_PY) log(`pre: ${await py(fs.readFileSync(process.env.PRE_PY, "utf8"))}`);
    for (const [text, seconds] of steps) await step(text, seconds);
    if (process.env.POST_PY) log(`post: ${await py(fs.readFileSync(process.env.POST_PY, "utf8"))}`);
    log(`all: ${(await js(`(window.__all || []).filter((t) => !/gui|homescreen|namespace|ovos.midi.events|ovos.midi.pcm/.test(t)).join(" ")`) || "").slice(-2500)}`);
  } else {
    if (process.env.PRE_PY) log(`pre: ${await js(`window.emkay.call("python", {code: ${JSON.stringify(fs.readFileSync(process.env.PRE_PY, "utf8"))}})`)}`);
  let n = await spoken();
    const ASK = process.env.ASK || "can you sing a song?", COAX = process.env.COAX || "come on";
    log(`> ${ASK}`);
    await say(ASK);
    await until(`window.__bus.filter((t) => /speak:/.test(t)).length > ${n}`, 60, "the shy answer");
    log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).pop()`)}`);
    await sleep(4500);
    n = await spoken();
    log(`> ${COAX}`);
    await say(COAX);
    await until(`window.__bus.filter((t) => /speak:/.test(t)).length > ${n}`, 60, "okay then");
    log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).slice(${n}).join(" | ")`)}`);
    await sleep(6000);
    marks.wait_from = Date.now();
    await until(`window.__bus.some((t) => /^ovos\\.midi\\.play$/.test(t))`, 600, "the song");
    marks.wait_to = Date.now();
    log(`clips: ${await js(`window.__bus.filter((t) => /clip/.test(t)).join(" | ")`)}`);
    log(`song starts (prepared in ${((marks.wait_to - marks.wait_from) / 1000).toFixed(0)}s)`);
    await until(`window.__bus.includes("ovos.karaoke.ended")`, 180, "the end of the song");
    await sleep(6000);
    log(`  ${await js(`window.__bus.filter((t) => /speak:/.test(t)).slice(-1).join("")`)}`);
    await sleep(2000);
    if (process.env.POST_PY) log(`post: ${await js(`window.emkay.call("python_async", {code: ${JSON.stringify(fs.readFileSync(process.env.POST_PY, "utf8"))}})`)}`);
  }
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
