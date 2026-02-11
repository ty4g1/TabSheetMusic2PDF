# Tab Sheet Music to PDF

A simple tool that converts video tabs from the [Tab Sheet Music YouTube channel](https://www.youtube.com/@tabsheetmusic) into paginated PDF files.

## Features

* **Automated Conversion:** Takes a YouTube video URL and extracts the tabs.
* **Paginated Output:** Automatically arranges the tabs into a clean PDF format.

## Installation

1.  Clone or download this repository.
2.  Install the required dependencies:

```bash
pip install -r requirements.txt

```

## Usage

Run the script using Python, providing the YouTube URL as an argument:

```bash
python main.py <youtube_url>

```

**Example:**

```bash
python main.py "https://www.youtube.com/watch?v=example123"

```

## Output

Once the script finishes running, you can find your generated PDF in the `output` folder located in the project directory.

## Limitations

> **Note:** This tool is specifically designed and tested **only** for videos from the [Tab Sheet Music](https://www.youtube.com/@tabsheetmusic) channel. It is not built to work with other YouTube channels or video formats.