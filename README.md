# Caption Reflow

Wrap the text in a plain SRT file without changing cue numbers, timestamps or word order. Use it after generating captions when an editor or delivery format needs shorter lines. The defaults are 42 characters per line and two lines per cue.

## Run it

Use Python 3.10 or later. There are no packages to install.

```sh
python3 caption_reflow.py recording.srt > recording.wrapped.srt
python3 -m unittest -v
```

Set `--width` and `--max-lines` for a different layout. Use a separate output filename so the shell keeps your original file. If a cue cannot fit at its existing times, the command prints the cue number to stderr and exits with status 1 before writing caption text. Change the layout limits or revise that cue in your subtitle editor.

The input is plain-text UTF-8 SRT. The tool normalizes whitespace inside each cue and preserves cue timing lines. Width counts Unicode code points. Review layout in your target player, especially with wide glyphs or combining marks. Styled captions, language-specific line breaking, transcription and retiming are outside this tool's scope.

## Upstream example

To generate input with [whisper.cpp](https://github.com/ggml-org/whisper.cpp/tree/96ec4d9823e9d0211944172da35f9f29134af990), build its CLI and obtain its English Tiny checkpoint using the upstream instructions. Then run the tools with a compatible 16 kHz WAV file.

```sh
whisper-cli -m ggml-tiny.en.bin -f recording.wav -l en -t 4 -ng -osrt -of recording
python3 caption_reflow.py recording.srt > recording.wrapped.srt
```

whisper.cpp's `--max-len` adjusts segment length during transcription. Caption Reflow operates on text inside existing cues, so you can keep the timings of an SRT that has already been reviewed. The request for line controls is documented in [whisper.cpp issue #3640](https://github.com/ggml-org/whisper.cpp/issues/3640).

Caption Reflow is MIT-licensed. whisper.cpp is separately [MIT-licensed](https://github.com/ggml-org/whisper.cpp/blob/96ec4d9823e9d0211944172da35f9f29134af990/LICENSE) and was used as an external program in verification. This repository distributes no upstream code, model weights, or sample audio.
