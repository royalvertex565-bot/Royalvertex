# Royalvertex — VoiceStudio setup

Self-hosted [VoiceStudio](https://voicestudio.sh) ([source](https://github.com/debpalash/voicestudio)):
an on-device AI voice studio for voice cloning, voice design, dubbing, dictation,
transcription and narration in 646 languages.

This repo runs the official Docker image (`ghcr.io/debpalash/voicestudio`) with a
browser UI. Nothing leaves your machine except model downloads from Hugging Face.

## Requirements

- Docker with Compose v2
- CPU works; NVIDIA GPU needs the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html); AMD needs the `amdgpu` driver (ROCm)
- About 10 GB free disk for the image and models

## Quick start

```bash
git clone <this repo> && cd Royalvertex
./scripts/setup.sh          # auto-detects GPU; or: ./scripts/setup.sh cpu|gpu|rocm
```

The script creates `.env`, generates an admin API key, pulls the image and starts it.
Open **http://localhost:3900** and paste the API key it printed.
The first run downloads several GB of model weights.

## Everyday commands

```bash
./scripts/vs.sh status     # is it running?
./scripts/vs.sh logs       # follow logs
./scripts/vs.sh stop|start|restart
./scripts/vs.sh update     # pull the newest image and recreate
./scripts/vs.sh key        # print the API key again
```

## Configuration (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `OMNIVOICE_API_KEY` | generated | Admin key the UI asks for |
| `VOICESTUDIO_PROFILE` | `cpu` | `cpu`, `gpu` or `rocm` |
| `VOICESTUDIO_TAG` | `stable` | `stable`, `latest` or an exact version |
| `VOICESTUDIO_PORT` | `3900` | Host port |
| `VOICESTUDIO_BIND` | `127.0.0.1` | Use `0.0.0.0` for LAN access, only behind HTTPS/auth |
| `HF_TOKEN` | empty | Hugging Face token for gated models |
| `OMNIVOICE_ANALYTICS_DISABLED` | `1` | Analytics off |

Data (models, voices, projects) lives in the `voicestudio-data` Docker volume and
survives updates. Back it up before deleting containers.

## Other ways to install

- Desktop app (macOS/Windows/Linux): `curl -fsSL https://voicestudio.sh/install | sh`
  or [download a release](https://github.com/debpalash/VoiceStudio/releases/latest)
- Android APK: on the releases page

## Licensing

VoiceStudio is AGPL-3.0. The default OmniVoice model weights are **non-commercial
(CC-BY-NC)**. Check each model's licence in the Model Manager before client or paid work;
commercial code licensing is available through [VoiceStudio Pro](https://voicestudio.sh/pro).

## Productions

- [`production/01-opening`](production/01-opening/README.md) — 15s Kerala backwaters opening:
  shot prompts, narration (record in VoiceStudio), sound cues and an ffmpeg assembly script.
