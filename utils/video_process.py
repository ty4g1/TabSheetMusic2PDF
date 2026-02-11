import cv2
import os
import numpy as np

def extract_sheet_music(video_path, output_folder, noise_threshold=30, min_pixels_changed=2000):
    """
    Extracts frames based on changes. 
    MODIFIED: When a change is detected, it saves the SUBSEQUENT processed frame 
    rather than the current one (useful for letting page turns 'settle').
    """

    os.makedirs(output_folder, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    
    saved_count = 0
    prev_frame_gray = None
    
    # Flag to trigger saving the *next* processed frame
    pending_save = False
    
    # Skip frames to run faster (1 = check every frame, 5 = check every 5th)
    frame_skip = 5 
    frame_idx = 0

    print(f"Processing sheet music: {video_path}")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_skip != 0:
            frame_idx += 1
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # --- INITIALIZATION ---
        if prev_frame_gray is None:
            # Always save the very first frame to start
            # Assuming crop_sheet_music is defined elsewhere in your code
            processed_frame = crop_sheet_music(frame) 
            cv2.imwrite(os.path.join(output_folder, f"sheet_{saved_count:04d}.png"), processed_frame)
            
            prev_frame_gray = gray
            saved_count += 1
            frame_idx += 1
            continue

        # --- LOGIC BRANCH ---
        
        # Branch A: We detected a change in the PREVIOUS loop, so we save THIS frame.
        if pending_save:
            filename = os.path.join(output_folder, f"sheet_{saved_count:04d}.png")
            processed_frame = crop_sheet_music(frame)
            cv2.imwrite(filename, processed_frame)
            
            # Reset logic
            prev_frame_gray = gray  # Update baseline to this new saved frame
            pending_save = False    # Reset flag
            saved_count += 1
            
        # Branch B: Check for changes to trigger a save on the NEXT loop.
        else:
            # 1. Calculate absolute difference
            diff = cv2.absdiff(prev_frame_gray, gray)

            # 2. Threshold the difference
            _, diff_mask = cv2.threshold(diff, noise_threshold, 255, cv2.THRESH_BINARY)

            # 3. Count changed pixels
            changed_pixel_count = np.count_nonzero(diff_mask)

            # 4. Trigger flag if enough pixels changed
            if changed_pixel_count > min_pixels_changed:
                pending_save = True
                
                # IMPORTANT: We do NOT update prev_frame_gray here.
                # We want to compare the 'settled' frame against the OLD static frame
                # to confirm the transition, but usually, we just wait for the next loop to lock it in.

        frame_idx += 1

    cap.release()
    print("Done.")

def crop_sheet_music(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 1. Sort contours by size (largest to smallest)
    # This helps us look at the biggest candidates first
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    found_sheet_music = False

    for cnt in contours:
        # 2. Get the area of the contour
        area = cv2.contourArea(cnt)
        
        # 3. Filter out small stuff (Text/Logos)
        # We ignore anything smaller than 5000 pixels (adjust this based on your image resolution)
        if area < 5000:
            continue

        # 4. Optional: Check shape (Aspect Ratio)
        # Sheet music is usually a wide rectangle.
        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = w / float(h)
        
        # If it's roughly rectangular (wider than it is tall)
        if aspect_ratio > 1.0:
            cropped_music = image[y:y+h, x:x+w]
            found_sheet_music = True
            return cropped_music

    if not found_sheet_music:
        print("No valid sheet music found")