from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

AUDIO_EXTENSIONS = {
    ".mp3", ".m4a", ".wav", ".aac", ".flac", ".ogg", ".webm", ".opus"
}

MODEL_OPTIONS = {
    "1": ("small", 0.20),
    "2": ("medium", 0.45),
    "3": ("large-v3", 1.00),
}


def format_timestamp(seconds: float, srt: bool = False) -> str:
    milliseconds = int((seconds - int(seconds)) * 1000)
    total_seconds = int(seconds)

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60

    if srt:
        return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"

    return f"{hours:02}:{minutes:02}:{secs:02}"


def format_duration(seconds: float) -> str:
    minutes = seconds / 60

    if minutes < 1:
        return f"{seconds:.0f} sec"

    return f"{minutes:.1f} min"


def find_audio_files(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]

    if input_path.is_dir():
        return sorted(
            file
            for file in input_path.iterdir()
            if file.suffix.lower() in AUDIO_EXTENSIONS
        )

    raise FileNotFoundError(f"Invoer bestaat niet: {input_path}")


def get_duration_seconds(audio_file: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_file),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    return float(result.stdout.strip())


def choose_model(audio_files: list[Path]) -> str:
    total_duration = sum(get_duration_seconds(file) for file in audio_files)

    print("\nAudiolengte totaal:", format_duration(total_duration))
    print("\nSchatting transcriptietijd per model:")

    for key, (model_name, speed_factor) in MODEL_OPTIONS.items():
        estimated_time = total_duration * speed_factor
        print(f"{key}. {model_name:<8} ± {format_duration(estimated_time)}")

    choice = input("\nKies model [1/2/3]: ").strip()

    if choice not in MODEL_OPTIONS:
        raise ValueError("Ongeldige keuze. Kies 1, 2 of 3.")

    return MODEL_OPTIONS[choice][0]


def write_txt(output_file: Path, audio_file: Path, segments, info) -> None:
    with output_file.open("w", encoding="utf-8") as f:
        f.write(f"Bestand: {audio_file.name}\n")
        f.write(f"Taal: {info.language}\n")
        f.write(f"Taalwaarschijnlijkheid: {info.language_probability:.2f}\n\n")

        for segment in segments:
            start = format_timestamp(segment.start)
            end = format_timestamp(segment.end)
            text = segment.text.strip()
            f.write(f"[{start} - {end}] {text}\n")


def write_srt(output_file: Path, segments) -> None:
    with output_file.open("w", encoding="utf-8") as f:
        for index, segment in enumerate(segments, start=1):
            start = format_timestamp(segment.start, srt=True)
            end = format_timestamp(segment.end, srt=True)
            text = segment.text.strip()

            f.write(f"{index}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{text}\n\n")


def write_json(output_file: Path, audio_file: Path, segments, info) -> None:
    data = {
        "file": audio_file.name,
        "language": info.language,
        "language_probability": info.language_probability,
        "segments": [
            {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
            }
            for segment in segments
        ],
    }

    with output_file.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def transcribe_file(
    model: WhisperModel,
    audio_file: Path,
    output_dir: Path,
    language: str,
    output_format: str,
    beam_size: int,
    vad_filter: bool,
) -> None:
    print(f"\nTranscriberen: {audio_file}")

    segments_iter, info = model.transcribe(
        str(audio_file),
        language=language,
        beam_size=beam_size,
        vad_filter=vad_filter,
    )

    segments = []
    last_reported = 0

    for segment in segments_iter:
        segments.append(segment)

        progress = int((segment.end / info.duration) * 100)

        if progress >= last_reported + 10:
            print(
                f"Voortgang: {progress}% "
                f"({format_timestamp(segment.end)} / {format_timestamp(info.duration)})"
            )
            last_reported = progress

    output_dir.mkdir(parents=True, exist_ok=True)

    if output_format in {"txt", "all"}:
        write_txt(output_dir / f"{audio_file.stem}.txt", audio_file, segments, info)

    if output_format in {"srt", "all"}:
        write_srt(output_dir / f"{audio_file.stem}.srt", segments)

    if output_format in {"json", "all"}:
        write_json(output_dir / f"{audio_file.stem}.json", audio_file, segments, info)

    print(f"Voortgang: 100% ({format_timestamp(info.duration)} / {format_timestamp(info.duration)})")
    print(f"Klaar: {audio_file.name}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lokale transcriptie van audio met faster-whisper."
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Pad naar audiobestand of map met audiobestanden.",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output"),
        help="Uitvoermap. Standaard: output",
    )

    parser.add_argument(
        "-m",
        "--model",
        default="ask",
        help="Whisper-model. Gebruik ask, small, medium of large-v3. Standaard: ask",
    )

    parser.add_argument(
        "-l",
        "--language",
        default="nl",
        help="Taalcode. Voor Nederlands: nl. Standaard: nl",
    )

    parser.add_argument(
        "-f",
        "--format",
        choices=["txt", "srt", "json", "all"],
        default="txt",
        help="Uitvoerformaat. Standaard: txt",
    )

    parser.add_argument(
        "--beam-size",
        type=int,
        default=5,
        help="Beam size. Hoger kan iets nauwkeuriger maar trager zijn. Standaard: 5",
    )

    parser.add_argument(
        "--no-vad",
        action="store_true",
        help="Schakel voice activity detection uit.",
    )

    parser.add_argument(
        "--device",
        default="auto",
        help="Device: auto, cpu, cuda. Standaard: auto",
    )

    parser.add_argument(
        "--compute-type",
        default="auto",
        help="Compute type: auto, int8, float16, float32. Standaard: auto",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    audio_files = find_audio_files(args.input)

    if not audio_files:
        print(f"Geen audiobestanden gevonden in: {args.input}")
        return

    if args.model == "ask":
        args.model = choose_model(audio_files)

    print(f"\nModel laden: {args.model}")

    model = WhisperModel(
        args.model,
        device=args.device,
        compute_type=args.compute_type,
    )

    for audio_file in audio_files:
        transcribe_file(
            model=model,
            audio_file=audio_file,
            output_dir=args.output,
            language=args.language,
            output_format=args.format,
            beam_size=args.beam_size,
            vad_filter=not args.no_vad,
        )


if __name__ == "__main__":
    main()