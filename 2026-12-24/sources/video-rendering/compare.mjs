// Run with Node.js and an FFmpeg build with libx264. No input files required.
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, statSync, writeFileSync } from "node:fs";
import { cpus, tmpdir } from "node:os";
import { join } from "node:path";
import { performance } from "node:perf_hooks";
import assert from "node:assert/strict";

const size = process.argv[2] ?? "1280x720";
assert(["1280x720", "3840x2160"].includes(size));
const cwd = mkdtempSync(join(tmpdir(), "concat-demo-"));
const ff = (...args) => execFileSync("ffmpeg", [
  "-nostdin", "-hide_banner", "-v", "error", "-xerror", ...args
], { cwd, encoding: "utf8" });

function frameHashes(file) {
  return ff("-i", file, "-f", "framemd5", "-").split("\n")
    .filter(line => line && !line.startsWith("#"))
    .map(line => line.split(",").at(-1).trim());
}

try {
  const x264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"];
  for (const [name, filter] of [["a", "null"], ["b", "hflip"]]) {
    ff("-f", "lavfi", "-i", "testsrc2=size=" + size + ":rate=30:duration=5",
       "-vf", filter, "-an", ...x264, name + ".mp4");
  }
  writeFileSync(join(cwd, "clips.txt"), "file 'a.mp4'\nfile 'b.mp4'\n");
  const modes = { copy: ["-c:v", "copy"], x264 };
  if (process.platform === "darwin" && ff("-encoders").includes("h264_videotoolbox")) {
    modes.videoToolbox = ["-c:v", "h264_videotoolbox", "-allow_sw", "0", "-b:v", "6M"];
  }
  const names = Object.keys(modes);
  const exportClip = (name, output) => ff("-f", "concat", "-safe", "1",
    "-i", "clips.txt", "-an", ...modes[name], output);
  const source = [...frameHashes("a.mp4"), ...frameHashes("b.mp4")];
  assert.equal(source.length, 300);
  const results = {};
  for (const name of names) {
    exportClip(name, name + "-warm.mp4");
    results[name] = { args: modes[name], ms: [] };
  }
  // Rotate starting order. Each timed run creates a new output file.
  for (let round = 0; round < 3; round++) {
    for (let i = 0; i < names.length; i++) {
      const name = names[(i + round) % names.length];
      const output = name + round + ".mp4";
      const start = performance.now();
      exportClip(name, output);
      results[name].ms.push(Math.round((performance.now() - start) * 10) / 10);
    }
  }
  for (const name of names) {
    const r = results[name];
    r.medianMs = [...r.ms].sort((a, b) => a - b)[1];
    const last = name + "2.mp4";
    r.lastBytes = statSync(join(cwd, last)).size;
    const frames = frameHashes(last);
    assert.equal(frames.length, 300);
    r.identicalDecodedFrames = frames.filter((hash, i) => hash === source[i]).length;
  }
  assert.equal(results.copy.identicalDecodedFrames, 300);
  console.log(JSON.stringify({ size, cpu: cpus()[0].model, platform: process.platform,
    ffmpeg: ff("-version").split("\n")[0], results }, null, 2));
} finally {
  rmSync(cwd, { recursive: true, force: true });
}
