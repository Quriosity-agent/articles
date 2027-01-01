// Run in an empty scratch directory. Requires Node 22+, ffmpeg, ffprobe and smear.
// Example: SMEAR=/absolute/path/to/smear node compare.mjs
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync, statSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { platform, arch, cpus } from "node:os";
import { createHash } from "node:crypto";
import { performance } from "node:perf_hooks";
import assert from "node:assert/strict";

const dir = mkdtempSync(resolve("smear-test-"));
const binaries = { ffmpeg: "ffmpeg", smear: process.env.SMEAR || "smear" };
const cmd = (bin, args) => execFileSync(bin, args, { cwd: dir, encoding: "utf8", maxBuffer: 8e6 });
const ff = args => cmd("ffmpeg", ["-v", "error", "-nostdin", "-xerror", ...args]);
const signature = data => createHash("sha256").update(data).digest("hex");
const report = {
  cpu: cpus()[0].model, platform: platform(), arch: arch(), node: process.version,
  ffmpeg: cmd("ffmpeg", ["-version"]).split("\n")[0],
  smear_binary_sha256: process.env.SMEAR ? signature(readFileSync(process.env.SMEAR)) : null,
  units: "wall-clock ms including process startup, one warm-up per tool and case",
  cases: {}
};
ff(["-f","lavfi","-i","testsrc2=size=640x360:rate=30:duration=6",
    "-f","lavfi","-i","anullsrc=r=48000:cl=stereo:d=6",
    "-c:v","libvpx-vp9","-crf","30","-b:v","0","-speed","6","-row-mt","1",
    "-threads","4","-c:a","libopus","-b:a","96k","short.webm"]);
ff(["-stream_loop","9","-i","short.webm","-c","copy","long.webm"]);

function probe(file) {
  ff(["-i",file,"-map","0:v:0","-map","0:a:0","-f","null","-"]);
  const info = JSON.parse(cmd("ffprobe", ["-v","error","-show_streams","-show_packets",
    "-show_format","-show_data_hash","sha256","-show_entries",
    "format=duration:stream=index,codec_name,codec_type:packet=stream_index,data_hash,pts_time",
    "-of","json",file]));
  return {
    bytes: statSync(resolve(dir, file)).size, duration: info.format.duration,
    streams: info.streams.map(s => {
      const packets = info.packets.filter(p => p.stream_index === s.index);
      assert.ok(packets.length && packets.every(p => p.data_hash?.startsWith("SHA256:")));
      return { type:s.codec_type, codec:s.codec_name, packets:packets.length,
        first_pts:packets[0].pts_time, last_pts:packets.at(-1).pts_time,
        payload_sequence:signature(packets.map(p => p.data_hash).join("\n")) };
    })
  };
}
function run(tool,args) {
  const started = performance.now();
  const r = spawnSync(binaries[tool],args,{ cwd:dir, env:{ ...process.env, SMEAR_SAY:"1" }, encoding:"utf8" });
  const ms = performance.now() - started;
  if (r.status !== 0) throw Error(r.error?.message || r.stderr);
  const route = tool === "ffmpeg" ? "ffmpeg" :
    r.stderr.split("\n").find(l => /smear: (done by smear|ffmpeg does it)/.test(l));
  assert.ok(route, "Unconfirmed execution route");
  return {ms: +ms.toFixed(3), route};
}
for (const [name,input,flags,n] of [
  ["copy6","short.webm","-c copy",11],
  ["copy60","long.webm","-c copy",11],
  ["h264","short.webm","-c:v libx264 -crf 23 -preset fast -c:a aac -b:a 128k",7]
]) {
  const data = report.cases[name] = { input: probe(input), flags };
  const tools = Object.keys(binaries);
  let iteration = 0;
  const out = t => name + "-" + t + "-" + iteration + ".mp4";
  const args = t => ["-y","-i",input,...flags.split(" "),out(t)];
  for (const t of tools) data[t] = {route:run(t,args(t)).route, ms:[]};
  for (let i=0; i<n; i++) for (const t of (i%2 ? [...tools].reverse() : tools)) {
    iteration = i + 1;
    const {ms,route} = run(t,args(t));
    assert.equal(route,data[t].route);
    data[t].ms.push(ms);
  }
  for (const t of tools) {
    const item = data[t];
    item.median = [...item.ms].sort((a,b)=>a-b)[Math.floor(n/2)];
    item.output = probe(out(t));
  }
  data.ratio = +(data.ffmpeg.median/data.smear.median).toFixed(3);
  if (name === "copy6") data.untimedOverwriteRoute = run("smear",args("smear")).route;
  console.log(name, data.ffmpeg.median, data.smear.median, data.ratio, data.smear.route);
}
writeFileSync(resolve(dir,"results.json"), JSON.stringify(report,null,2)+"\n");
console.log(dir);
