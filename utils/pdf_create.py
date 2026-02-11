import os
from fpdf import FPDF
from PIL import Image

def create_tab_pdf(folder_path, title, youtube_link, icon_path, output_folder):
    # 1. Setup PDF
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=False)
    
    # 2. Layout Settings
    page_height = 297
    page_width = 210
    
    # The vertical black line position
    # We move it to 25mm to give space for the icon on the left
    spine_x = 25         
    spine_width = 1.0    
    
    # Content areas
    # Tabs start exactly to the right of the spine
    tabs_x = spine_x + (spine_width / 2)
    printable_width = page_width - tabs_x - 10 
    
    # Icon settings
    icon_width = 15      # Size of the YouTube icon
    icon_y_start = 12    # How far down the page the icon starts

    # 3. Helper: Draw Spine (Runs on every page)
    def draw_spine():
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(spine_width)
        # Draw line from very top (0) to very bottom (297)
        pdf.line(spine_x, 0, spine_x, page_height)

    # 4. Start Generation
    pdf.add_page()
    draw_spine()
    
    # --- HEADER SECTION (Page 1 Only) ---
    
    # A. Place Icon (Left of Spine)
    # Calculate X to center it in the margin space, or right-align it against the spine
    icon_x = spine_x - icon_width - 2 # 2mm gap from spine
    
    # Draw the icon image
    # Note: We don't specify height (h=0), so it scales proportionally to width
    pdf.image(icon_path, x=icon_x, y=icon_y_start, w=icon_width)
    
    # Make the icon clickable (add a transparent link box over it)
    # We assume the icon is roughly square; if wide, adjust h accordingly
    pdf.link(icon_x, icon_y_start, icon_width, icon_width, youtube_link)

    # B. Place Title (Right of Spine)
    pdf.set_xy(tabs_x + 2, icon_y_start + 2) # Align text vertically with icon
    pdf.set_font("Helvetica", style='B', size=24)
    pdf.multi_cell(printable_width, 10, title)
    
    # Set cursor for the first tab image
    # We start below the icon/title area
    cursor_y = max(pdf.get_y(), icon_y_start + icon_width) + 5

    # 5. Process Tab Images
    valid_extensions = ('.png', '.jpg', '.jpeg', '.bmp')
    image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(valid_extensions)]
    image_files.sort()

    print(f"Stitching {len(image_files)} tabs...")

    for image_file in image_files:
        full_path = os.path.join(folder_path, image_file)
        
        with Image.open(full_path) as img:
            aspect = img.height / img.width
            
        pdf_image_height = printable_width * aspect
        
        # Check Page Break
        if cursor_y + pdf_image_height > (page_height - 10):
            pdf.add_page()
            draw_spine()
            cursor_y = 15 # Start at top on new pages (no header needed)
            
        # Place Tab Image
        pdf.image(full_path, x=tabs_x, y=cursor_y, w=printable_width)
        
        # Move cursor down (flush fit, no extra spacing)
        cursor_y += pdf_image_height
        
    output_filename = os.path.join(output_folder, f"{title}.pdf")
    os.makedirs(output_folder, exist_ok=True)
    pdf.output(output_filename)
    print(f"PDF Saved: {output_filename}")