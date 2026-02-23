import os
import sys
import shutil

"""
Script is triggered by an Automator Folder Action 
when a new file is added to the Downloads folder. 

    Bash Script in Automator:
    #!/bin/bash
    say "Download Automator has started."

    for f in "$@"
    do
	    /usr/bin/python3 "path/script_name.py" "$f" >> ~/Desktop/dl-automator-log.txt 2>&1
    done

    say "Downloads Automator has ended."

It will move the new file to a corresponding folder based on its file type. 
If the file type is not recognized, it will be moved to an "Others" folder. 
"""

#Dowloads folder path
downloads_path = os.path.expanduser("~/Downloads")

# Define file type mapping
target_paths = {
    "Images": [".png", ".jpg", ".jpeg", ".svg", ".gif", ".bmp"],
    "Documents": [".pdf", ".docx", ".txt", ".md", ".xlsx", ".pptx", ".csv"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Installers": [".dmg", ".pkg", ".iso", ".exe", ".msi", ".app"],
    "Media": [".mp3", ".mp4", ".mov", ".avi", ".wav"],
}

#Move file to the corresponding folder
def move_file(file_path, folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path, exist_ok=True)

    try:
        shutil.move(file_path, os.path.join(folder_path, os.path.basename(file_path)))
        print(f"Moved {file_path} to {folder_path}/")
        moved = True
    except Exception as e:
        print(f"Error moving file {file_path} to {folder_path}: {e}")


if __name__ == "__main__":
    os.system("say 'Script is running.'") #speak out loud that a new file has been downloaded
    if (len(sys.argv) > 1):
        recent_dl_file = sys.argv[1] #get recently downloaded file from the Automator input
        print(f"Recently downloaded file: {recent_dl_file}")

        _, ext = os.path.splitext(recent_dl_file)
        ext = ext.lower()
        file_path = os.path.join(downloads_path, recent_dl_file)

        moved = False
        for folder, extensions in target_paths.items():
            if ext in extensions:
                folder_path = os.path.join(downloads_path, folder)
                move_file(file_path, folder_path)
                moved = True
                break
        
        if not moved and ext != "":
            others_path = os.path.join(downloads_path, "Others")
            move_file(file_path, others_path)
    
    os.system("say 'Script is finished.'") #speak out loud that a new file has been downloaded
