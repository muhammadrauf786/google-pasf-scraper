import subprocess
import os
import json
import time

# Path to the Chrome executable on Windows
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

# Path to the Chrome Local State to find all actual profiles automatically
LOCAL_STATE_PATH = r"C:\Users\Shahzad Sial\AppData\Local\Google\Chrome\User Data\Local State"
EXTENSION_PATH = r"E:\PASF\pasf-extension"

def get_profiles():
    if not os.path.exists(LOCAL_STATE_PATH):
        print("Local State file not found.")
        return []
    try:
        user_data_dir = os.path.dirname(LOCAL_STATE_PATH)
        with open(LOCAL_STATE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        profiles_info = data.get("profile", {}).get("info_cache", {})
        
        profiles = []
        for p in profiles_info.keys():
            if p in ["System Profile", "guest_profile"]:
                continue
            
            # Check if extension is loaded and enabled in this profile
            is_loaded = False
            for pref_name in ["Preferences", "Secure Preferences"]:
                pref_path = os.path.join(user_data_dir, p, pref_name)
                if os.path.exists(pref_path):
                    try:
                        with open(pref_path, 'r', encoding='utf-8', errors='ignore') as pf:
                            pref_data = json.load(pf)
                        settings = pref_data.get("extensions", {}).get("settings", {})
                        for ext_id, ext_info in settings.items():
                            ext_path = ext_info.get("path", "")
                            if "pasf-extension" in ext_path.lower():
                                state = ext_info.get("state", 1)
                                disable_reasons = ext_info.get("disable_reasons", [])
                                if state == 1 and not disable_reasons:
                                    is_loaded = True
                                    break
                        if is_loaded:
                            break
                    except Exception:
                        pass
            if is_loaded:
                profiles.append(p)
                
        sorted_profiles = sorted(profiles, key=lambda x: int(x.split()[1]) if len(x.split()) > 1 and x.split()[1].isdigit() else 0)
        return sorted_profiles[:6]
    except Exception as e:
        print(f"Error reading profiles: {e}")
        return []

def launch_profiles():
    profiles = get_profiles()
    if not profiles:
        print("No profiles found to launch.")
        return

    print(f"Found {len(profiles)} profiles. Launching Chrome for each profile with the extension loaded...")
    
    for profile in profiles:
        print(f"Launching Chrome with profile: {profile}")
        # Build chrome launch command with profile-directory and load-extension flags
        cmd = [
            CHROME_PATH,
            f"--profile-directory={profile}",
            f"--load-extension={EXTENSION_PATH}",
            "--no-first-run"
        ]
        try:
            # Launch without blocking the script
            subprocess.Popen(cmd)
            time.sleep(1.5)  # Delay between launches to prevent CPU spikes
        except Exception as e:
            print(f"Failed to launch profile {profile}: {e}")

if __name__ == "__main__":
    launch_profiles()
