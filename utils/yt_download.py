import yt_dlp
import re
import os

def sanitize_title(title):
    """
    Removes specific words from the title (case-insensitive) and cleans up extra spaces.
    """
    # List of words/characters to remove
    blocklist = ['guitar', 'tutorial', 'easy', 'slow', r'\|', 'tab']
    
    # Create a regex pattern: \b ensures whole word matching, re.IGNORECASE handles casing
    # We join them with OR (|)
    pattern = r'\b(?:' + '|'.join(blocklist) + r')\b'
    
    # Remove the blocked words
    # Note: re.sub with flags needs the regex object or the flags argument
    clean_title = re.sub(pattern, '', title, flags=re.IGNORECASE)
    
    # Also remove the literal pipe character if it wasn't caught by \b boundaries 
    # (pipes often don't have word boundaries like letters do)
    clean_title = clean_title.replace('|', '')

    # Clean up double spaces or leading/trailing whitespace left behind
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