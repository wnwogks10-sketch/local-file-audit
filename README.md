# Local File Audit

Find files with equal sizes and SHA-256 hashes in a chosen folder. A second command reads UTF-8 text without changing console settings or the source file.

## Usage

Python 3.10 or later. No packages, credentials, or network connection required.

```sh
python audit_files.py examples/files
python read_utf8.py examples/files/alpha.txt
python -m unittest discover -s tests -v
```

The example reports alpha.txt and beta.txt as duplicates. unique.txt has different content. Scanning only prints a report; it never chooses a keeper, deletes a file, or copies files. Exit codes: 0 for a completed scan, 1 for a scan with recorded errors, 2 for invalid input. Skips appear separately and do not change the exit code.

The UTF-8 reader removes an optional BOM from its output, preserves line endings, and rejects invalid UTF-8. It prints the full file content. It does not repair other encodings or hide secrets.

## Scope

Use a stable, trusted local directory. Symbolic links, Windows reparse points, and files marked offline or recall-on-access are skipped. Cloud filesystem behavior varies; these flags are not a guarantee against downloading cloud files. Do not point the command at a changing or adversarial directory. The before/after size, timestamp, and inode check detects some concurrent edits, not every race.

Reports contain relative filenames and content hashes. Filenames can reveal private information. Review reports before sharing. Matching hashes do not establish that either copy is safe to remove. Hard links may appear as duplicate paths; the tool does not estimate reclaimable disk space. Hidden files are included when readable.

## Origin

Prepared with AI assistance from local file-audit and UTF-8 reading utilities. Personal paths, cloud inventory records, backup rules, and deletion actions were removed. These public commands and synthetic tests were prepared separately; no private files are bundled. This is a small portfolio utility with no claim of external adoption.

## License

[MIT](LICENSE).
