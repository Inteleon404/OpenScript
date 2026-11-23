
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import random
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional


class Colors:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


HOMOGLYPHS_MAP: Dict[str, List[str]] = {
    'a': ['à', 'á', 'â', 'ã', 'ä', 'å', 'ɑ', 'А', 'Α', 'Ꭺ', 'Ａ', '𝔄', '𝕬', '𝒜', '𝐀', '𝐴', '𝘈', '𝙰', '𝖠', '𝗔', '𝘼', '𝚨', '𝑨', 'ⓐ', 'Ⓐ', '🅐', '🅰', '𝔞', '𝖆', '𝒶', '𝗮', '𝘢'],
    'b': ['Ь', 'Ꮟ', 'Ƅ', 'ᖯ', '𝐛', '𝑏', '𝒃', '𝓫', '𝔟', '𝕓', '𝖇', '𝗯', '𝘣', '𝙗', '𝚋'],
    'c': ['ϲ', 'с', 'ƈ', 'ȼ', 'ḉ', 'ⲥ', '𝐜', '𝑐', '𝒄', '𝓬', '𝔠', '𝕔', '𝖈', '𝗰', '𝘤', '𝙘', '𝚌'],
    'd': ['ԁ', 'ժ', 'Ꮷ', '𝐝', '𝑑', '𝒅', '𝓭', '𝔡', '𝕕', '𝖉', '𝗱', '𝘥', '𝙙', '𝚍'],
    'e': ['е', 'ҽ', 'ё', '℮', 'ė', 'ę', '𝐞', '𝑒', '𝒆', '𝓮', '𝔢', '𝕖', '𝖊', '𝗲', '𝘦'],
    'f': ['ғ', 'ƒ', '𝐟', '𝑓', '𝒇', '𝓯', '𝔣', '𝖋', '𝗳'],
    'g': ['ɡ', 'ց', '𝐠', '𝑔', '𝒈', '𝓰', '𝔤', '𝖌', '𝗴'],
    'h': ['һ', 'հ', '𝐡', '𝒉', '𝓱', '𝔥', '𝕙', '𝖍', '𝗵'],
    'i': ['і', 'ı', 'ɩ', 'ӏ', 'Ⅰ', '𝐢', '𝑖', '𝒊', '𝓲', '𝔦', '𝕚', '𝖎', '𝗶'],
    'j': ['ј', 'ϳ', '𝐣', '𝑗', '𝒋', '𝓳', '𝔧', '𝖏', '𝗷'],
    'k': ['κ', 'к', 'қ', '𝐤', '𝑘', '𝒌', '𝓴', '𝔨', '𝖐', '𝗸'],
    'l': ['ⅼ', 'ӏ', 'Ɩ', '𝐥', '𝑙', '𝒍', '𝓵', '𝔩', '𝖑', '𝗹'],
    'm': ['м', 'ṃ', '𝐦', '𝑚', '𝒎', '𝓶', '𝔪', '𝖒', '𝗺'],
    'n': ['ո', 'п', 'ռ', '𝐧', '𝑛', '𝒏', '𝓷', '𝔫', '𝖓', '𝗻'],
    'o': ['о', 'ο', 'օ', '૦', 'Ｏ', '𝐨', '𝑜', '𝒐', '𝓸', '𝔬', '𝖔', '𝗼'],
    'p': ['р', 'ρ', '𝐩', '𝑝', '𝒑', '𝓹', '𝔭', '𝖕', '𝗽'],
    'q': ['ԛ', 'գ', '𝐪', '𝑞', '𝒒', '𝓺', '𝔮'],
    'r': ['г', 'ᴦ', '𝐫', '𝑟', '𝒓', '𝓻', '𝔯', '𝖗', '𝗿'],
    's': ['ѕ', 'Տ', 'ʂ', '𝐬', '𝑠', '𝒔', '𝓼', '𝔰', '𝖘', '𝘀'],
    't': ['т', 'τ', '𝐭', '𝑡', '𝒕', '𝓽', '𝔱', '𝖙', '𝘁'],
    'u': ['υ', 'ս', 'ц', '𝐮', '𝑢', '𝒖', '𝓾', '𝔲', '𝖚', '𝘂'],
    'v': ['ν', 'ѵ', '𝐯', '𝑣', '𝒗', '𝓿', '𝔳', '𝖛', '𝘃'],
    'w': ['ԝ', 'ա', '𝐰', '𝑤', '𝒘', '𝔀', '𝔴', '𝖜', '𝘄'],
    'x': ['х', 'χ', '×', '𝐱', '𝑥', '𝒙', '𝔁', '𝔵', '𝖝', '𝘅'],
    'y': ['у', 'ү', 'ყ', '𝐲', '𝑦', '𝒚', '𝔂', '𝔶', '𝖞', '𝘆'],
    'z': ['ᴢ', 'ʐ', '𝐳', '𝑧', '𝒛', '𝔃', '𝔷', '𝖟', '𝘇'],
}


def banner() -> None:
    print(f"""{Colors.CYAN}{Colors.BOLD}
    ╦ ╦╔═╗╔╦╗╔═╗
    ║║║║╣  ║ ║ ║
    ╚╩╝╚═╝ ╩ ╚═╝

    UNICODE HOMOGLYPH ENGINE
    {Colors.RESET}""")


def get_all_variations(text: str) -> Dict[str, List[str]]:
    """Return all unique variations for input letters."""
    return {
        char: list(dict.fromkeys(HOMOGLYPHS_MAP[char]))
        for char in text.lower()
        if char in HOMOGLYPHS_MAP
    }


def display_variations(text: str) -> None:
    """Display every available Unicode variation."""
    variations = get_all_variations(text)

    print(f"\n{Colors.BOLD}{Colors.CYAN}")
    print("=" * 60)
    print("             ALL HOMOGLYPH VARIATIONS")
    print("=" * 60)
    print(Colors.RESET)

    if not variations:
        print(f"{Colors.YELLOW}No mapped ASCII letters found.{Colors.RESET}")
        return

    total = 0

    for char, variants in variations.items():
        print(
            f"\n{Colors.YELLOW}[{char.upper()}]{Colors.RESET} "
            f"({len(variants)} variants)"
        )

        for index, variation in enumerate(variants, 1):
            name = unicodedata.name(variation, "UNKNOWN")
            print(
                f"  {index:02d}. {Colors.GREEN}{variation}"
                f"{Colors.RESET} | {name}"
            )

        total += len(variants)

    print(f"\n{Colors.CYAN}{'=' * 60}")
    print(f"Unique letters: {len(variations)}")
    print(f"Total variations: {total}")
    print(f"{'=' * 60}{Colors.RESET}")


def transform_text(
    text: str,
    intensity: int = 50,
    seed: Optional[int] = None
) -> str:
    """Generate a randomized Unicode transformation."""
    if not 0 <= intensity <= 100:
        raise ValueError("Intensity must be between 0 and 100.")

    rng = random.Random(seed)
    result = []

    for char in text:
        variants = HOMOGLYPHS_MAP.get(char.lower())

        if variants and rng.randint(1, 100) <= intensity:
            result.append(rng.choice(variants))
        else:
            result.append(char)

    return ''.join(result)


def analyze_text(text: str) -> Dict[str, int]:
    """Return basic Unicode character statistics."""
    non_ascii = sum(ord(char) > 127 for char in text)

    return {
        "Total characters": len(text),
        "ASCII characters": len(text) - non_ascii,
        "Non-ASCII characters": non_ascii,
        "Unique characters": len(set(text)),
    }


def read_input(args: argparse.Namespace, parser) -> str:
    """Read text from CLI argument, file, or interactive input."""
    if args.text is not None:
        return args.text

    if args.input:
        path = Path(args.input)

        if not path.is_file():
            parser.error(f"File not found: {path}")

        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            parser.error(f"Input error: {error}")

    try:
        return input(f"{Colors.YELLOW}Enter text: {Colors.RESET}")
    except EOFError:
        parser.error("No input provided.")
        return ""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unicode Homoglyph Engine"
    )

    parser.add_argument("-t", "--text", help="Text to analyze")
    parser.add_argument("-i", "--input", help="Read text from file")
    parser.add_argument("-o", "--output", help="Save transformed text")
    parser.add_argument(
        "--intensity",
        type=int,
        default=50,
        help="Transformation probability (0-100)"
    )
    parser.add_argument("--seed", type=int, help="Random seed")
    parser.add_argument(
        "--no-transform",
        action="store_true",
        help="Display variations without transformation"
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Display Unicode statistics"
    )

    args = parser.parse_args()

    if args.text is not None and args.input:
        parser.error("Use --text or --input, not both.")

    if not 0 <= args.intensity <= 100:
        parser.error("--intensity must be between 0 and 100.")

    if args.output and args.no_transform:
        parser.error("--output requires transformation to be enabled.")

    banner()
    source = read_input(args, parser)

    display_variations(source)

    if not args.no_transform:
        try:
            transformed = transform_text(
                source,
                intensity=args.intensity,
                seed=args.seed
            )
        except ValueError as error:
            parser.error(str(error))

        print(f"\n{Colors.BOLD}{Colors.CYAN}")
        print("=" * 60)
        print("                 TRANSFORMATION")
        print("=" * 60)
        print(Colors.RESET)

        print(f"{Colors.YELLOW}Original:{Colors.RESET}")
        print(source)
        print(f"\n{Colors.GREEN}Transformed:{Colors.RESET}")
        print(transformed)

        if args.output:
            try:
                Path(args.output).write_text(
                    transformed,
                    encoding="utf-8"
                )
                print(
                    f"\n{Colors.GREEN}[+] Saved: {args.output}"
                    f"{Colors.RESET}"
                )
            except OSError as error:
                parser.error(f"Output error: {error}")

    if args.analyze:
        print(f"\n{Colors.BOLD}TEXT ANALYSIS{Colors.RESET}")

        for key, value in analyze_text(source).items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}[!] Interrupted{Colors.RESET}")
        sys.exit(130)
