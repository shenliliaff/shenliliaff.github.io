import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const spec = JSON.parse(fs.readFileSync(path.join(root, 'scripts/xhs-openai-countersues-apple.json')));
const out = path.join(root, 'public', spec.audio);
const ffmpeg = path.join(root, 'node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe');
const sampleRate = 24000;
const silence = (ms) => Buffer.alloc(Math.round(sampleRate * ms / 1000) * 2);
const parts = [silence(220)];
let samples = parts[0].length / 2;
const captions = spec.sentences.map((line, index) => {
  const file = path.join(path.dirname(out), `line-${String(index).padStart(2, '0')}.wav`);
  const wav = execFileSync(ffmpeg, ['-v', 'error', '-i', file, '-ar', String(sampleRate), '-ac', '1', '-c:a','pcm_s16le','-f','wav','pipe:1']);
  let chunk = 12;
  while (chunk + 8 < wav.length && wav.toString('ascii',chunk,chunk+4) !== 'data') {
    const size = wav.readUInt32LE(chunk+4);
    chunk += 8 + size + size % 2;
  }
  if (chunk + 8 >= wav.length) throw Error(`Missing WAV data: ${file}`);
  const pcm = wav.subarray(chunk+8);
  let first = 0, last = pcm.length / 2;
  while (first < last && Math.abs(pcm.readInt16LE(2 * first)) < 110) first++;
  while (last > first && Math.abs(pcm.readInt16LE(2 * (last - 1))) < 110) last--;
  if (last - first < sampleRate / 4) throw Error(`Silent narration: ${file}`);
  const spoken = pcm.subarray(2 * Math.max(0, first - 360), 2 * Math.min(pcm.length / 2, last + 720));
  const startMs = Math.round(samples * 1000 / sampleRate);
  samples += spoken.length / 2;
  const endMs = Math.round(samples * 1000 / sampleRate);
  const pause = silence(line.pauseAfterMs ?? 310);
  parts.push(spoken, pause);
  samples += pause.length / 2;
  return {text: line.text ?? line, startMs, endMs, timestampMs: null, confidence: null};
});
const encode = (buffer, destination, filter) => {
  const header = Buffer.alloc(44);
  header.write('RIFF'); header.writeUInt32LE(36+buffer.length,4); header.write('WAVEfmt ',8);
  header.writeUInt32LE(16,16); header.writeUInt16LE(1,20); header.writeUInt16LE(1,22);
  header.writeUInt32LE(sampleRate,24); header.writeUInt32LE(sampleRate*2,28); header.writeUInt16LE(2,32); header.writeUInt16LE(16,34);
  header.write('data',36); header.writeUInt32LE(buffer.length,40);
  execFileSync(ffmpeg, ['-y','-v','error','-f','wav','-i','pipe:0','-af',filter,'-ar','48000','-c:a','libmp3lame','-b:a','192k',destination], {input:Buffer.concat([header,buffer])});
};
encode(Buffer.concat(parts), out, 'loudnorm=I=-17:TP=-1.5:LRA=8');
const probe = path.join(path.dirname(ffmpeg), 'ffprobe.exe');
const duration = Number(execFileSync(probe, ['-v','error','-show_entries','format=duration','-of','csv=p=0',out], {encoding:'utf8'}).trim());
const frames = Math.ceil((duration + 0.30) * spec.fps);
if (frames / spec.fps < 55 || frames / spec.fps > 72) throw Error(`Narration duration outside target: ${duration.toFixed(3)}s`);
const timeline = {title: spec.title, date: spec.date, voice: 'Microsoft Huihui Desktop', fps: spec.fps, audio: spec.audio, audioDurationSeconds: duration, durationInFrames: frames, captions};
for (const [file, value] of [[spec.captions, captions], [spec.timeline, timeline]]) fs.writeFileSync(path.join(root,'src',file), JSON.stringify(value,null,2)+'\n');

const music = new Float32Array(Math.ceil((frames / spec.fps + 0.2) * sampleRate));
const beat = 60 / 68;
const chords = [[50,57,60,65],[46,53,57,62],[48,55,62,64],[45,52,55,62],[53,57,60,67],[43,50,57,62],[46,53,60,65],[45,52,59,64]];
for (let bar = 0; bar * 4 * beat < music.length / sampleRate; bar++) {
  const chord = chords[bar % chords.length];
  for (const [degree, offset, gain] of [[0,0,.17],[2,.75,.085],[1,1.5,.075],[3,2.75,.10]]) {
    const start = Math.round((bar * 4 + offset) * beat * sampleRate);
    const frequency = 440 * 2 ** ((chord[degree] - 69) / 12);
    for (let pos = start; pos < Math.min(music.length,start + sampleRate * 3); pos++) {
      const time = (pos-start)/sampleRate, phase = 2*Math.PI*frequency*time;
      music[pos] += gain*Math.min(1,time/.018)*Math.exp(-1.9*time)*(Math.sin(phase)+.22*Math.sin(2*phase)*Math.exp(-3*time));
    }
  }
}
const raw = Buffer.alloc(music.length*2);
music.forEach((value,index) => raw.writeInt16LE(Math.round(32767*value*Math.min(1,(music.length-index)/sampleRate)),2*index));
encode(raw,path.join(path.dirname(out),'score.mp3'),'anull');
console.log(`${duration.toFixed(3)}s audio, ${frames} frames; starts: ${captions.map(caption => (caption.startMs/1000).toFixed(2)).join(', ')}`);