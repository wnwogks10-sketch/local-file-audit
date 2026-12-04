"""Print a UTF-8 file, removing an optional BOM without changing the file."""
import argparse
from pathlib import Path
import sys

def read_utf8(path):
    return Path(path).read_bytes().decode('utf-8-sig').encode('utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    args = parser.parse_args()
    try:
        output = read_utf8(args.file)
    except (OSError, UnicodeError) as exc:
        print('Unable to read UTF-8: ' + type(exc).__name__, file=sys.stderr)
        return 2
    sys.stdout.buffer.write(output)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
