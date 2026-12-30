import asyncio
import os
import json
import edge_tts
import subprocess

PROJECT_DIR = "/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama"
BUILD_DIR = os.path.join(PROJECT_DIR, "build")
os.makedirs(BUILD_DIR, exist_ok=True)

VOICE = "zh-CN-YunyangNeural" # 权威高张力播音男声
RATE = "+5%"
PITCH = "+0Hz"

SHOTS_DATA = [
    {
        "id": "shot_01",
        "act": "00-05s 黄金开局 · 远古入侵",
        "tagline": "⚡ 微观吞噬 · 生命逆转",
        "hook": "你真的以为，你是身体唯一的统治者？",
        "text": "你真的以为，你是自己身体唯一的统治者？二十亿年前，一场险些毁灭地球所有生命的微观吞噬，彻底改写了生命代码！",
        "prompt": "Cinematic macro biology, extreme close-up of primordial archaea cell engulfing aerobic proteobacterium 2 billion years ago, violent cell membrane deformation, dark ocean hydrothermal vent, bioluminescent blue and gold energy burst, photorealistic, 8k documentary."
    },
    {
        "id": "shot_02",
        "act": "05-18s 叙事升级 · 异种寄宿",
        "tagline": "🧬 独立环状DNA · 母系遗咒",
        "hook": "它根本不是你的器官，而是潜伏的远古异种！",
        "text": "线粒体根本不是你进化的器官，而是一个被吞噬后活下来的独立外来生命！它拥有独立于细胞核的环状DNA，甚至只通过母亲的卵子血脉单向遗传——你的身体里，寄宿着一个二十亿年从未被驯服的远古异种！",
        "prompt": "Cinematic 3D scientific visualization, glowing mitochondria organelle with intricate inner cristae folds, mysterious floating circular plasmid mtDNA double helix rotating, emitting pulsating cyan and violet light, dark microscopic laboratory, Unreal Engine 5 render."
    },
    {
        "id": "shot_03",
        "act": "18-48s 情绪高潮 · 停战与死刑",
        "tagline": "🔥 万亿ATP引擎 · 细胞凋亡死刑",
        "hook": "万亿能量货币狂飙！掌控死刑开关！",
        "text": "内共生停战协议生效！它为你制造万亿级 ATP 能量货币，点燃复杂多细胞生命的文明火种！但代价极其残酷：它掌控了你细胞凋亡的死刑开关！一旦线粒体外膜破裂释放细胞色素c，整座生命大厦将在数秒内启动自毁程序！",
        "prompt": "Epic high speed macro cinematography, ATP synthase molecular motor spinning like a hyperdrive turbine, generating golden bursts of energy sparks, followed by fiery red reactive oxygen species shockwaves and apoptotic cytochrome c release, dark cinematic sci-fi bioluminescence, 8k."
    },
    {
        "id": "shot_04",
        "act": "48-62s 绝望悬念 · 现实主权收银",
        "tagline": "💎 能量失控 · 逆龄真相",
        "hook": "你究竟是宿主，还是被圈养的皮囊？",
        "text": "现代前沿医学发现：人体所有衰老、神经退行与绝症的源头，都指向这台失控的发动机！它究竟是你的能量奴隶，还是真正圈养人类的微观神明？进入蓝果短剧，下一集解密：能量死刑与逆龄真相！",
        "prompt": "Cinematic transition from microscopic mitochondrial energy network to glowing human neural synapses and aging silhouette, digital matrix holographic countdown, cybernetic sci-fi biology, dramatic volumetric lighting, Christopher Nolan cinematic grade."
    }
]

async def generate_narration():
    print("🎙️ 正在生成 Edge-TTS 48kHz 高张力台词音轨...")
    shot_audio_files = []
    
    for i, shot in enumerate(SHOTS_DATA):
        out_wav = os.path.join(BUILD_DIR, f"{shot['id']}_voice.wav")
        out_mp3 = os.path.join(BUILD_DIR, f"{shot['id']}_voice.mp3")
        
        communicate = edge_tts.Communicate(shot["text"], VOICE, rate=RATE, pitch=PITCH)
        await communicate.save(out_mp3)
        
        # Convert to 48kHz stereo WAV
        cmd = [
            "ffmpeg", "-y", "-i", out_mp3,
            "-ar", "48000", "-ac", "2", out_wav
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        
        # Probe exact duration
        probe = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", out_wav
        ]).decode().strip()
        duration = float(probe)
        shot["duration"] = duration
        shot["voice_wav"] = out_wav
        shot_audio_files.append(out_wav)
        print(f"  ✅ {shot['id']}: 时长 {duration:.2f}s | {shot['text'][:25]}...")

    # Concatenate all voices
    concat_list_file = os.path.join(BUILD_DIR, "voice_concat.txt")
    with open(concat_list_file, "w") as f:
        for w in shot_audio_files:
            f.write(f"file '{w}'\n")
            
    full_voice = os.path.join(BUILD_DIR, "narration_full_48k.wav")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_list_file, "-c:a", "pcm_s16le", full_voice
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    total_dur = sum(s["duration"] for s in SHOTS_DATA)
    print(f"\n🎉 台词总时长: {total_dur:.2f}秒 (约 {int(total_dur)} 秒)")

    # Save shot metadata
    with open(os.path.join(PROJECT_DIR, "mitochondria_shots.json"), "w", encoding="utf-8") as f:
        json.dump(SHOTS_DATA, f, ensure_ascii=False, indent=2)
        
    # Generate Subtitle SRT
    srt_path = os.path.join(PROJECT_DIR, "subtitles.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        current_time = 0.0
        for i, shot in enumerate(SHOTS_DATA):
            start = current_time
            end = start + shot["duration"]
            current_time = end
            
            def fmt_srt(t):
                hrs = int(t // 3600)
                mins = int((t % 3600) // 60)
                secs = int(t % 60)
                msecs = int((t - int(t)) * 1000)
                return f"{hrs:02d}:{mins:02d}:{secs:02d},{msecs:03d}"
                
            f.write(f"{i+1}\n")
            f.write(f"{fmt_srt(start)} --> {fmt_srt(end)}\n")
            f.write(f"{shot['text']}\n\n")
            
    print(f"📝 字幕文件生成: {srt_path}")

if __name__ == "__main__":
    asyncio.run(generate_narration())
