import re
from pathlib import Path
from uuid import uuid4

import soundfile as sf
import torch
from huggingface_hub import snapshot_download
from sparktts.models.bicodec import BiCodec
from sparktts.utils.file import load_config
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models" / "khmer_sparktts_final"
OUTPUT_DIR = BASE_DIR / "outputs"

# Load your trained checkpoint once when the server starts.
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_DIR, local_files_only=True, dtype=torch.float32
).eval()

# Download the decoder that turns the model's audio tokens into sound.
decoder_dir = Path(snapshot_download(
    "unsloth/Spark-TTS-0.5B",
    allow_patterns=["config.yaml", "BiCodec/*"],
))
decoder = BiCodec.load_from_checkpoint(decoder_dir / "BiCodec").eval()
sample_rate = int(load_config(decoder_dir / "config.yaml")["sample_rate"])


@torch.inference_mode()
def generate_speech(text):
    # Tell Spark-TTS to read this text aloud.
    prompt = (
        f"<|task_tts|><|start_content|>{text.strip()}"
        "<|end_content|><|start_global_token|>"
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    prompt_length = inputs.input_ids.shape[1]

    # Retry if the model produces an incomplete set of audio tokens.
    for _ in range(5):
        output = model.generate(
            **inputs,
            max_new_tokens=2048,
            do_sample=True,
            temperature=0.8,
            top_k=50,
            pad_token_id=tokenizer.eos_token_id,
        )
        tokens = tokenizer.decode(
            output[0, prompt_length:], skip_special_tokens=False
        )

        voice = re.findall(r"<\|bicodec_global_(\d+)\|>", tokens)
        speech = re.findall(r"<\|bicodec_semantic_(\d+)\|>", tokens)
        if len(voice) == 32 and speech and "<|end_semantic_token|>" in tokens:
            break
    else:
        raise RuntimeError("Could not generate complete audio. Try a shorter sentence.")

    # Convert the audio tokens into a waveform and save it.
    voice_ids = torch.tensor([[list(map(int, voice))]])
    speech_ids = torch.tensor([list(map(int, speech))])
    waveform = decoder.detokenize(speech_ids, voice_ids).squeeze().numpy()

    OUTPUT_DIR.mkdir(exist_ok=True)
    audio_path = OUTPUT_DIR / f"{uuid4().hex}.wav"
    sf.write(audio_path, waveform, sample_rate)
    return audio_path