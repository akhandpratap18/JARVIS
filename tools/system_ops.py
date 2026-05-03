import os
import subprocess
import pathlib

def search_local_files(topic_or_filename: str, directory_path: str = None) -> str:
    """
    Searches for files containing the topic_or_filename keyword in the specified directory or Documents/Downloads by default.
    """
    if not directory_path:
        # Default to user's Documents and Downloads
        user_profile = os.environ.get('USERPROFILE', os.path.expanduser('~'))
        search_dirs = [
            os.path.join(user_profile, 'Documents'),
            os.path.join(user_profile, 'OneDrive', 'Documents'),
            os.path.join(user_profile, 'Downloads'),
            os.path.join(user_profile, 'OneDrive', 'Desktop')
        ]
    else:
        lower_dir = directory_path.lower().strip("\\/")
        user_profile = os.environ.get('USERPROFILE', os.path.expanduser('~'))
        if "download" in lower_dir:
            search_dirs = [os.path.join(user_profile, 'Downloads')]
        elif "document" in lower_dir:
            search_dirs = [os.path.join(user_profile, 'Documents'), os.path.join(user_profile, 'OneDrive', 'Documents')]
        elif "desktop" in lower_dir:
            search_dirs = [os.path.join(user_profile, 'Desktop'), os.path.join(user_profile, 'OneDrive', 'Desktop')]
        elif os.path.isabs(directory_path):
            search_dirs = [directory_path]
        else:
            search_dirs = [os.path.join(user_profile, directory_path)]
        
    results = []
    
    for s_dir in search_dirs:
        try:
            path_obj = pathlib.Path(s_dir)
            if not path_obj.exists():
                continue
                
            # Search recursively using rglob
            for f in path_obj.rglob(f"*{topic_or_filename}*"):
                if f.is_file():
                    results.append(str(f))
                    if len(results) >= 10:  # limit to 10 results
                        break
        except Exception as e:
            pass
        if len(results) >= 10:
            break
            
    if not results:
        return f"No files found matching '{topic_or_filename}'."
        
    return "Found files:\n" + "\n".join(results)

def open_application(app_name: str) -> str:
    """
    Tries to open common applications on Windows based on the app_name provided (e.g. 'Spotify', 'VSCode', 'Antigravity').
    """
    app_target = app_name.lower()
    
    # Common app executions or process names on Windows
    # If the app is in PATH, it can be launched directly
    app_commands = {
        "chrome": "start chrome",
        "google chrome": "start chrome",
        "notepad": "notepad",
        "spotify": "start spotify:", # Spotify URI scheme
        "vscode": "code .",          # Visual Studio Code CLI
        "visual studio code": "code .",
        "antigravity": "start antigravity" # Assuming it is registered
    }
    
    cmd = app_commands.get(app_target)
    
    try:
        if cmd:
            subprocess.Popen(cmd, shell=True)
            return f"Successfully launched {app_name}."
        else:
            # Try to just launch it by name as a fallback
            subprocess.Popen(f"start {app_name}", shell=True)
            return f"Attempted to launch {app_name}."
    except Exception as e:
        return f"Failed to open {app_name}: {str(e)}"

def list_directory(directory_path: str = None) -> str:
    """
    Lists files and folders in a specified directory.
    If no directory_path is provided, defaults to listing Documents and Downloads.
    """
    if not directory_path:
        user_profile = os.environ.get('USERPROFILE', os.path.expanduser('~'))
        dirs_to_list = [
            os.path.join(user_profile, 'Documents'),
            os.path.join(user_profile, 'OneDrive', 'Documents'),
            os.path.join(user_profile, 'Downloads'),
            os.path.join(user_profile, 'OneDrive', 'Desktop')
        ]
    else:
        lower_dir = directory_path.lower().strip("\\/")
        user_profile = os.environ.get('USERPROFILE', os.path.expanduser('~'))
        if "download" in lower_dir:
            dirs_to_list = [os.path.join(user_profile, 'Downloads')]
        elif "document" in lower_dir:
            dirs_to_list = [os.path.join(user_profile, 'Documents'), os.path.join(user_profile, 'OneDrive', 'Documents')]
        elif "desktop" in lower_dir:
            dirs_to_list = [os.path.join(user_profile, 'Desktop'), os.path.join(user_profile, 'OneDrive', 'Desktop')]
        elif os.path.isabs(directory_path):
            dirs_to_list = [directory_path]
        else:
            dirs_to_list = [os.path.join(user_profile, directory_path)]
        
    output = []
    for d in dirs_to_list:
        try:
            path_obj = pathlib.Path(d)
            if not path_obj.exists():
                output.append(f"Directory not found: {d}")
                continue
            
            items = list(path_obj.iterdir())
            files = [f.name for f in items if f.is_file()]
            folders = [f.name for f in items if f.is_dir()]
            
            # Format nicely, limit to a reasonable number so we don't blow up the context window
            folder_str = ", ".join(folders[:15]) if folders else "None"
            file_str = ", ".join(files[:30]) if files else "None"
            
            if len(folders) > 15: folder_str += f" ... (+{len(folders)-15} more)"
            if len(files) > 30: file_str += f" ... (+{len(files)-30} more)"
                
            output.append(f"Contents of {d}:\nFolders: {folder_str}\nFiles: {file_str}")
        except Exception as e:
            output.append(f"Error reading {d}: {str(e)}")
            
    return "\n\n".join(output)
