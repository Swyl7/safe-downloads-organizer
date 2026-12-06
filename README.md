Safe Downloads Organizer

A small Python command-line tool that sorts files in one folder into category folders. It uses only the Python standard library and works on Windows, macOS, and Linux.

## Safety first

The default mode is a preview. It prints the planned moves and does not change any files. Add `--apply` only after reviewing the preview. Existing files are never overwritten; a number is added to a destination name when needed.

The tool only considers regular files directly inside the folder you specify. It does not recurse into subfolders, delete files, or upload anything.

## Requirements

- Python 3.10 or newer

## Usage

Preview the proposed changes:

```powershell
python safe_downloads_organizer.py "$HOME\Downloads"
```

Apply the moves after checking the preview:

```powershell
python safe_downloads_organizer.py "$HOME\Downloads" --apply
```

On macOS or Linux, use a path such as `~/Downloads` instead.

## Categories

- `Images`: common image formats
- `Documents`: office files, PDFs, text, and spreadsheets
- `Audio`: common audio formats
- `Video`: common video formats
- `Archives`: ZIP, 7z, RAR, and tar formats
- `Other`: files whose extensions are not in the lists above

Files without an extension are left where they are.

## Limitations

This first version handles files in one folder only. It does not inspect file contents, infer types, or decide what should be deleted. If a move fails, the program reports the error and continues with the remaining planned moves.

## License

MIT. See [LICENSE](LICENSE).
