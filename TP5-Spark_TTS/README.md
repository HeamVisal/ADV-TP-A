# TP5 — Khmer Text-to-Speech with Spark-TTS

In this practical, I fine-tuned **Spark-TTS 0.5B** to read Khmer text aloud.
I prepared the speech data, trained the model on a Colab T4 GPU, tested the
generated audio, and saved the model to Google Drive. I also made a separate
notebook so I can use the saved model without training again.

## What I did

- Used the [OpenSLR Khmer TTS/ASR dataset](https://huggingface.co/datasets/djsamseng/openslr-khmer-tts-asr).
- Converted the Khmer text and recordings into Spark-TTS training sequences.
- Split 2,906 examples into **2,615 training** and **291 evaluation** examples.
- Ran **full fine-tuning** for one epoch in float32. All 506,634,112 model
  parameters were trainable, despite some original notebook labels saying LoRA.
- Generated Khmer speech and saved both the trained model and its tokenizer.

## Results from the latest saved run

| Item | Result |
|---|---|
| Training GPU | NVIDIA Tesla T4 |
| Training | 1 epoch, 327 optimizer steps |
| Effective training batch size | 8 |
| Learning rate | 0.0002 |
| Training time | About 1 hour 31 minutes |
| Average training loss | 5.2892 |
| Validation loss | 7.8352 at step 10 → 4.6046 at step 320 |

The falling validation loss shows that prediction improved during training.
It is not a percentage score for pronunciation or speech quality.

The separate inference notebook successfully loaded my saved model and generated
a **3.24-second audio clip** for `សួស្តី តើអ្នកសុខសប្បាយទេ`.
That is the audio's length, not the time taken to generate it. I tested sample
speech, but have not completed a formal pronunciation or intelligibility evaluation.

## Web interface test

I ran my trained model locally with Docker and FastAPI. I used the web page
to enter Khmer text, generate speech, and play the audio.

![Khmer text-to-speech interface with the generated audio player](interfaceTestingPics.png)

## Files and how to use them

The saved model files are in my [Google Drive folder](https://drive.google.com/drive/folders/1UyaMQqulTkLhCLcG-G8MjwefCj2Rfs8X?usp=sharing).

- [Training notebook](Spark_TTS_(0_5B)(1).ipynb): data preparation, training,
  speech generation, and saving to Drive.
- [Inference notebook](Spark_TTS_Khmer_Inference.ipynb): load my trained model,
  enter Khmer text, play the result, and download a WAV file.
- [Hugging Face links](linkHuggingFace.txt): reference links for this practical.

To generate speech, open the **inference notebook in Colab**, select a **T4 GPU**,
and run the cells in order. It loads the model from
`MyDrive/Spark-TTS/khmer_sparktts_final` and downloads the original BiCodec sound
decoder. The training dataset is not needed for this step.

For another sentence, change the text in **Cell 17** and rerun **Cell 19**.
**Cell 21** downloads the latest WAV. Audio is also saved to
`MyDrive/Spark-TTS/generated_audio`.

These cell numbers count all cells from the top, including Markdown cells;
they are not the execution numbers shown beside code cells.
