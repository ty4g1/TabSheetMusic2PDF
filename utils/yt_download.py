import yt_dlp
import re
import os
import unicodedata

def sanitize_title(title):
    # 1. Normalize Unicode characters (e.g., converts ’ to ', and é to e)
    # NFKD decomposes characters, then we encode to ascii and ignore errors
    title = unicodedata.normalize('NFKD', title)
    title = title.encode('ascii', 'ignore').decode('ascii')

    # 2. Define blocklist
    # Note: We removed the pipe from the regex because pipes don't have word boundaries (\b)
    blocklist = ['guitar', 'tutorial', 'easy', 'slow', 'tab']
    
    # Create pattern for whole words
    pattern = r'\b(?:' + '|'.join(blocklist) + r')\b'
    
    # 3. Remove blocked words (case-insensitive)
    clean_title = re.sub(pattern, '', title, flags=re.IGNORECASE)
    
    # 4. Remove specific non-compliant symbols and the pipe
    # This regex removes anything that isn't a letter, number, space, or basic punctuation
    clean_title = re.sub(r'[|/\\:?*<>"]', '', clean_title)

    # 5. Clean up extra whitespace
    return " ".join(clean_title.split())

def download_video(url, output_folder):
    """
    Downloads a video to the specified folder and returns the sanitized title.
    """
    # Ensure the output directory exists
    os.makedirs(output_folder, exist_ok=True)

    # 1. Extract info first to get the title for sanitization
    try:
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            original_title = info_dict.get('title', 'Unknown Title')
            
        # 2. Sanitize the title
        final_title = sanitize_title(original_title)
        
        # 3. Configure download options with the new path and title
        # We use os.path.join to handle folder paths correctly across OSs
        out_path = os.path.join(output_folder, f"{final_title}.%(ext)s")
        
        ydl_opts = {
            'format': 'best',
            'outtmpl': out_path,
            'noplaylist': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"Downloading: {final_title} (Original: {original_title})")
            ydl.download([url])
            print("Download complete!")
            
        return final_title

    except Exception as e:
        print(f"An error occurred: {e}")
        return None