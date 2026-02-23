import os
import sys
import shutil
from datetime import datetime, timedelta

"""
Instructions:
> Go to Downloads folder
> List all files/folders in the Downloads folder
> Skip folders or files starts with "." (hidden files)
> For each file, 
  - check the file extension 
  - move it to the corresponding folder (if the folder doesn't exist, create it)
  - if the file is older than a certain period (e.g., 30 days), delete it
"""

#Dowloads folder path
downloads_path = os.path.expanduser("~/Downloads")
days_threshold = 30

# Define file type mapping
target_paths = {
    "Images": [".png", ".jpg", ".jpeg", ".svg", ".gif", ".bmp"],
    "Documents": [".pdf", ".docx", ".txt", ".md", ".xlsx", ".pptx", ".csv"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Installers": [".dmg", ".pkg", ".iso", ".exe", ".msi", ".app"],
    "Media": [".mp3", ".mp4", ".mov", ".avi", ".wav"],
}

#Move file to the corresponding folder
def move_file(file, folder_path):
    file_path = os.path.join(downloads_path, file)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path, exist_ok=True)

    try:
        shutil.move(file_path, os.path.join(folder_path, file))
        print(f"Moved {file_path} to {folder_path}/")
        moved = True
    except Exception as e:
        print(f"Error moving file {file_path} to {folder_path}: {e}")


#Trash old files
def trash_old_file(file):
    file_path = os.path.join(downloads_path, file)
    now = datetime.now()
    cut_off_time = now - timedelta(days=days_threshold)
    file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
    print(f"Checking file: {file_path}, modified time: {file_mtime}")

    if file_mtime < cut_off_time:
        try:
            #os.remove(file_path)
            os.system(f'osascript -e \'tell app "Finder" to delete POSIX file {file_path}\'')
            print(f"Trashed old file: {file_path}")
            return True
        except Exception as e:
            print(f"Error trashing file {file_path}: {e}")
    
    return False


#Cleaning up ~/Downloads folder
def clean_dl_folder():
    os.chdir(downloads_path) #change the current directory to downloads folder
    
    for entry in os.listdir():
        if entry.startswith("."): #skip folder and hidden files
            continue

        if (os.path.isdir(entry) and 
            (entry != "Directories") and
            (entry != "Others") and
            (entry not in target_paths.keys())): #move directories to a separate folder
            target_dir_path = os.path.join(downloads_path, "Directories")
            move_file(entry, target_dir_path)
            continue
        
        if trash_old_file(entry): #trash old files first
            continue

        _, ext = os.path.splitext(entry)
        ext = ext.lower()
        moved = False

        for folder, extensions in target_paths.items():
            if ext in extensions:
                folder_path = os.path.join(downloads_path, folder)
                move_file(entry, folder_path)
                moved = True
                break
        
        if not moved and ext != "":
            others_path = os.path.join(downloads_path, "Others")
            move_file(entry, others_path)
            

if __name__ == "__main__":
    os.system("say 'Downloads Cleaner Script is being executed.'") #speak out loud that a new file has been downloaded
    clean_dl_folder()
    os.system("say 'Downloads Cleaner Script is finished.'") #speak out loud that a new file has been downloaded
