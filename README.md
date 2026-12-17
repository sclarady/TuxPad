# TuxPad

A native Qt text and source-code editor for Linux, in the spirit of Notepad++.

TuxPad is free software, released under the GNU General Public License, version 3 or later. It is an independent project and is not affiliated with or endorsed by Notepad++.

<p align="center">
  <img src="packaging/tuxpad-logo.png" alt="TuxPad logo" width="200">
</p>

## Highlights

- **Tabbed editing with split panes**: move tabs between panes and drag files in to open them
- **Syntax highlighting** powered by Scintilla (Python, Bash, JSON, XML, HTML, CSS, JavaScript, C/C++, SQL, Markdown, YAML and more)
- **Readable colors by default**: syntax colors that are hard to see on your background are brightened (or darkened) automatically, and every token color can be changed in **Settings → Syntax colors…**
- **Session recovery**: unsaved work is snapshotted regularly and restored after a crash
- **Safe saving**: atomic writes that keep file permissions, plus a version backup on every save
- **Encoding and line-ending control**: UTF-8, UTF-16, cp1252 and Latin-1; convert between LF, CRLF and CR
- **Themes**: Classic, Modern, Dark, Midnight, Retro and High Contrast, with a customizable toolbar

## Install

TuxPad is packaged as a `.deb` for Debian, Ubuntu, Kubuntu and derivatives.

```bash
sudo apt install ./tuxpad_2.5.8_all.deb
```

This pulls in the dependencies automatically:

- `python3`
- `python3-pyqt6`
- `python3-pyqt6.qsci`
- `python3-pyqt6.qtsvg`

Launch it from your application menu (Utility / Text Editor) or run:

```bash
tuxpad [file ...]
```

Upgrading is the same command with the newer file. Your settings and backups are kept.

To remove it:

```bash
sudo apt remove tuxpad
```

## Features

### Editing

- Multiple selections, column (rectangular) selection and column insert
- Bookmarks with next / previous, clear, and copy of bookmarked lines
- Macro recording and playback
- Smart paste
- Function list
- Code folding, word wrap, zoom, show whitespace and line endings, full screen, read-only mode
- Case conversion, tabs to spaces (and back)
- Line tools: sort, reverse, remove duplicate or blank lines, trim whitespace, join lines
- Insert date and time

### Search

- Find and replace with regular expressions, and a regex tester
- Find in open documents and find in files
- Replace in open documents, and across files on disk with a preview

### Files and viewing

- Side-by-side compare of two files
- Hex viewer and hex editor
- Large-file viewer
- CSV viewer / editor
- Live log monitor (follows a file as it grows)
- Document overview and file metadata
- Text encoding detection, and recovery of readable text from damaged files

### Linux tools

- Open the containing folder
- Folder workspace panel
- Command console (non-interactive), saved command library and interactive terminal
- Git status, diff and log
- Run a trusted script
- Create a desktop shortcut

### Utilities

- File version history and backup manager
- Checksums, and SHA-256 verification
- Duplicate file finder (hashes candidates, skips symlinks, can be cancelled)
- Batch rename with preview
- Format JSON and XML
- Base64 and URL encode / decode
- Password generator

### Appearance and settings

- Six built-in themes, configurable icon size and labels
- Customizable toolbar
- **Word wrap by default**: turn wrapping on once and it stays on every time you start TuxPad
- **Editor colors**: default text and background colors
- **Syntax colors**: see below
- Editable keyboard shortcuts (shortcut mapper)
- Import, export and backup of preferences
- Reset appearance to undo theme, toolbar and color changes

## Syntax colors

Open **Settings → Syntax colors…** with a file open (choose a language under **Tools → Change Syntax…** if none is set).

- Every token of the current language is listed, shown in its real color on your real editor background.
- Double-click a token, or select it and press **Change color…**, to pick a new color.
- Custom colors are marked and stay exactly as you chose them. They are saved per language, so Python and Bash are independent.
- Tokens with very low contrast are flagged in the list.
- **Reset token** and **Reset this language** undo your changes without touching anything else.
- **Automatically brighten colors that are hard to read on this background** (on by default) lifts low-contrast default colors to a readable level while keeping their hue. This is what fixes dark blue text on dark themes. Turn it off to see the original Scintilla colors.

**Settings → Editor colors** is separate: it only sets the default text and background colors.

## User guide, About and license

**Help → User guide (PDF)**, or the **F1** key, opens the illustrated user guide. It is written for people who prefer menus to the terminal, and covers installing, the window, files, search, themes and colors, the editing tools, backups and shortcuts. The PDF is installed at `/usr/share/tuxpad/TuxPad-User-Guide.pdf`.

**Help → About TuxPad** shows the version, the developer and copyright details, and the license.

- Click **Open the user guide (PDF)** to open the guide.
- Click **View the full license (PDF)** to open the complete GNU General Public License in your PDF viewer. It has a short plain-language summary on the first page and bookmarks for each section.
- Click **gnu.org** to read the license on the web.
- The license PDF is installed at `/usr/share/tuxpad/TuxPad-GPLv3-License.pdf`. If your system can't open either PDF automatically, TuxPad shows you where the file is saved.

The developer name and copyright line are built in. To add a website or change the description, create or edit `~/.config/tuxpad/about.json`:

```json
{
    "description": "Native Linux text editor and productivity toolkit.",
    "developer": "Shawn M. Clarady",
    "copyright": "Copyright © 2026 Shawn M. Clarady",
    "website": "https://example.com"
}
```

Empty values fall back to the built-in ones. Only `http://` and `https://` websites are shown.

## Data and privacy

TuxPad works entirely locally and makes no network connections.

| Path | Contents |
| --- | --- |
| `~/.local/share/tuxpad/session.json` | Open tabs and unsaved text for crash recovery |
| `~/.local/share/tuxpad/versions/` | Copies of each file taken before it is saved over |
| `~/.local/share/tuxpad/preferences.json` | Your settings, including colors, theme, toolbar and shortcuts |
| `~/.local/state/tuxpad/logs/` | Diagnostic log (rotating, 1 MB x 4); open it from **Help → Diagnostics** |
| `~/.config/tuxpad/about.json` | Optional overrides for **Help → About TuxPad** (description, developer, copyright, website) |

The data directory is created with owner-only permissions. Use **Secure document mode** (File menu) on a tab to exclude it from recovery snapshots and version backups. Existing backups are not erased when you enable it.

**Backup retention.** Versions are kept without limit by default. To cap them, use **Settings → Backup preferences** and set how many versions to keep per document. Older ones are then deleted on later saves, and TuxPad asks you to confirm first. **Settings → Backup manager** deletes backups older than a number of days after showing you the list.

If you are upgrading from ClearPad, TuxPad copies your previous session on first run.

## Keyboard shortcuts

| Action | Shortcut |
| --- | --- |
| New / Open / Save | Ctrl+N / Ctrl+O / Ctrl+S |
| Save As / Save All | Ctrl+Shift+S / Ctrl+Alt+S |
| Close tab / Exit | Ctrl+W / Ctrl+Q |
| Undo / Redo | Ctrl+Z / Ctrl+Y |
| Cut / Copy / Paste / Select all | Ctrl+X / Ctrl+C / Ctrl+V / Ctrl+A |
| Duplicate line | Ctrl+D |
| Find / Replace | Ctrl+F / Ctrl+H |
| Find next | F3 |
| Find in files | Ctrl+Shift+F |
| Go to line | Ctrl+G |
| Toggle / next / previous bookmark | Ctrl+F2 / F2 / Shift+F2 |
| Zoom in / out | Ctrl++ / Ctrl+- |
| Full screen | F11 |

Shortcuts can be changed under **Settings → Shortcut mapper**.

## Notes

- **Terminals.** The interactive terminal and **Run custom script** open your desktop's terminal. TuxPad tries the one that matches your desktop first (Konsole, GNOME Terminal, Xfce Terminal, MATE Terminal, QTerminal) and falls back to any other of those or xterm. If none is installed it tells you so. The command console works without any of them.
- Running scripts and shell commands uses your user permissions. TuxPad asks before running a script.
- The Syntax colors dialog needs a language to be selected, because colors belong to a language's tokens.

## Package contents

TuxPad is pure Python, so the package is architecture-independent (`Architecture: all`).

```text
/usr/bin/tuxpad                         launcher
/usr/share/tuxpad/*.py                  application modules (see below)
/usr/share/tuxpad/tuxpad-logo.png       logo
/usr/share/tuxpad/TuxPad-User-Guide.pdf      user guide (Help menu, F1, About window)
/usr/share/tuxpad/TuxPad-GPLv3-License.pdf   license (opened from the About window)
/usr/share/doc/tuxpad/copyright         Debian copyright file
/usr/share/applications/tuxpad.desktop
/usr/share/icons/hicolor/*/apps/tuxpad.png
```

## Project web page

The `docs/` folder holds a one-page website for GitHub Pages. To publish it: on GitHub open **Settings → Pages**, set **Source** to **Deploy from a branch**, choose branch `main` and folder `/docs`, then Save. The page appears at `https://sclarady.github.io/TuxPad/`. For each release, change the `VERSION` line near the bottom of `docs/index.html`.

## Repository layout

```text
src/tuxpad/        the Python source (modules listed below)
packaging/         launcher, .desktop file, icons, logo and Debian control/copyright files
build-deb.sh       builds the .deb from this repository
docs/              project web page for GitHub Pages
TuxPad-User-Guide.pdf, TuxPad-GPLv3-License.pdf, LICENSE
```

To build the package yourself, run `./build-deb.sh` in the repository folder. It needs `dpkg-deb` and writes `tuxpad_<version>_all.deb` next to the script. To run TuxPad straight from the source without installing it, use `python3 src/tuxpad/tuxpad.py` (needs `python3-pyqt6`, `python3-pyqt6.qsci` and `python3-pyqt6.qtsvg`).

## Source layout

The code is split into modules that mix into one `MainWindow` class (in `src/tuxpad/`).

| File | Responsibility |
| --- | --- |
| `tuxpad.py` | Entry point: creates the application and opens files given on the command line |
| `version.py` | Single source of the version, window title, developer name, copyright, license details and PDF locations |
| `common.py` | Shared imports, data paths, language map, atomic file writes |
| `window.py` | `MainWindow` class that assembles the modules below |
| `main_window.py` | Core menus, toolbar actions and startup |
| `editor.py` | Editor tabs and groups, syntax, encoding, line endings, transforms, workspace, shortcuts and preferences |
| `documents.py` | Open, save, close, session snapshots and recovery, version history, secure mode |
| `search.py` | Find / replace, find in files, bookmarks, regex tester, replace on disk |
| `appearance.py` | Themes, toolbar, editor colors, **syntax colors and contrast handling** |
| `tools.py` | Console, Git, hex tools, duplicate finder, macros, batch rename, CSV, log monitor, backups, About |
| `backups.py` | Version backup creation and optional retention |
| `terminal.py` | Launches whichever supported terminal is installed |
| `diagnostics.py` | Rotating log file |

## Changelog

### 2.5.8

- New **+** button just after the last tab opens a new tab. Each side of a split view has its own.
- Double-clicking the empty space beside the tabs also opens a new tab. Double-clicking a tab itself does nothing new.
- The user guide mentions both.

### 2.5.7

- Menu bar and menu text now always use the theme's own text and background colors, so the menu bar stays readable on themes with a light editing area whatever your system colors are.
- Disabled menu items are shown dimmed, and menu separators follow the theme.

### 2.5.6

- Menus now highlight the item under the mouse (and the keyboard selection), in every theme. Before, menu items gave no feedback when you pointed at them.
- The same highlight applies to the menu bar and uses the theme's accent color.

### 2.5.5

- New **Settings → Word wrap by default** option. When ticked, word wrap is on for every open tab and every file you open, and it is remembered the next time you start TuxPad.
- **View → Toggle Word Wrap** still switches wrapping for just the current tab.
- The user guide describes the new setting.

### 2.5.4

- Added an illustrated 20-page **user guide** (PDF) with screenshots of the real application, a contents page and bookmarks.
- Open it from **Help → User guide (PDF)**, with **F1**, or from the new link in the About window.
- If a PDF cannot be opened, TuxPad now shows where the file is saved instead of failing quietly.

### 2.5.3

- TuxPad is now licensed under the GNU General Public License, version 3 or later. A `LICENSE` file, a PDF copy of the license and a Debian copyright file are included.
- **Help → About TuxPad** is now a full window with the logo, version, developer, copyright and a link that opens the license PDF.
- Developer and copyright details are built in, so About is filled in even if `about.json` is empty or missing.

### 2.5.2

- Syntax colors that were hard to read, such as dark blue on dark themes, are now brightened automatically. User-chosen colors are never changed.
- **Settings → Syntax style configurator** is now **Syntax colors…**. It shows all tokens at once, previews them on the real background, flags low-contrast tokens, and adds **Reset token**, **Reset this language** and an auto-brighten option.
- **Reset appearance** also clears the auto-brighten setting.

### Changes between 2.4.1 and 2.5.1

- The single-file application was split into modules.
- Version backups can optionally be limited to the last N per document.
- A rotating diagnostic log was added, with **Help → Diagnostics**.
- The interactive terminal and script runner work with more terminals than Konsole.
- The desktop entry lists more file types, so TuxPad appears in more "Open with" menus.
- **Help → About** text can be customized in `~/.config/tuxpad/about.json`.
- **Settings → Backup preferences** and **Backup manager** were added.

## Roadmap

- Scalable SVG icon
- Replace the per-module function mixing with plain classes
- Add a short license notice to the top of each source file
- Add `pyproject.toml` and a Debian changelog
- Unit tests for file saving, encoding detection and backup retention
- Optional syntax color presets (for example a high-contrast set)

## License

Copyright © 2026 Shawn M. Clarady

TuxPad is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

TuxPad is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

The full text is in [LICENSE](LICENSE), and a PDF copy is in [TuxPad-GPLv3-License.pdf](TuxPad-GPLv3-License.pdf). In plain words: you may use, study, share and change TuxPad, and if you share it you must pass on the same freedoms and provide the source code.
