"""
Python Unwrap a plain text file - preserving paragraph breaks
"""
import argparse


def unwrap_text(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    paragraphs = []
    current_paragraph = []

    for line in lines:
        stripped = line.strip()
        if stripped == "":
            if current_paragraph:
                paragraphs.append(" ".join(current_paragraph))
                current_paragraph = []
            paragraphs.append("")  # Preserve blank line as paragraph break
        else:
            current_paragraph.append(stripped)

    if current_paragraph:
        paragraphs.append(" ".join(current_paragraph))

    return "\n".join(paragraphs)


def main():
    parser = argparse.ArgumentParser(description="Unwrap plain text while preserving paragraph breaks.")
    parser.add_argument("input_file", help="Path to the input text file")
    parser.add_argument("-o", "--output", help="Path to save the unwrapped output", default=None)

    args = parser.parse_args()
    unwrapped = unwrap_text(args.input_file)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(unwrapped)
        print(f"Unwrapped text saved to {args.output}")
    else:
        print(unwrapped)


if __name__ == "__main__":
    main()
