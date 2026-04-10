import subprocess
import traceback
import os


def fix(cpu, memory):
    """
    Legacy fix function - kept for backward compatibility
    New agent-based system uses fix_with_permission() instead
    """
    try:
        fixes_applied = []
        
        if cpu > 85:
            print("⚠️  High CPU detected - Attempting to close Chrome...")
            try:
                result = subprocess.run(
                    ["taskkill", "/F", "/IM", "chrome.exe"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    fixes_applied.append("Successfully closed Chrome processes")
                    print("✅ Chrome processes closed")
                else:
                    print(f"⚠️  Chrome not running or couldn't be closed: {result.stderr.strip()}")
                    
            except subprocess.TimeoutExpired:
                print("⚠️  Timeout while trying to close Chrome")
            except FileNotFoundError:
                print("⚠️  taskkill command not found (Windows only)")
            except Exception as e:
                print(f"⚠️  Error closing Chrome: {str(e)}")

        if memory > 85:
            print("⚠️  High memory detected - Attempting to free memory...")
            try:
                result = subprocess.run(
                    ["wmic", "process", "where", "name='chrome.exe'", "delete"],
                    capture_output=True,
                    text=True,
                    timeout=15
                )
                
                if result.returncode == 0:
                    fixes_applied.append("Successfully terminated Chrome via WMIC")
                    print("✅ Chrome processes terminated via WMIC")
                else:
                    print(f"⚠️  WMIC cleanup failed: {result.stderr.strip()}")
                    
            except subprocess.TimeoutExpired:
                print("⚠️  Timeout during WMIC cleanup")
            except FileNotFoundError:
                print("⚠️  wmic command not found (Windows only)")
            except Exception as e:
                print(f"⚠️  Error during WMIC cleanup: {str(e)}")
        
        if not fixes_applied:
            print("ℹ️  No auto-fix actions needed")
        else:
            print(f"✅ Auto-fix applied: {', '.join(fixes_applied)}")
            
    except Exception as e:
        print(f"❌ Critical error in auto-fixer: {type(e).__name__} - {str(e)}")
        traceback.print_exc()


def kill_chrome_processes():
    """Kill Chrome processes to free memory"""
    try:
        print("🔧 Killing Chrome processes...")
        
        result = subprocess.run(
            ["taskkill", "/F", "/IM", "chrome.exe"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ Chrome processes killed successfully")
            return True, "Chrome processes terminated"
        else:
            msg = f"Chrome not found or already closed"
            print(f"ℹ️  {msg}")
            return True, msg
            
    except subprocess.TimeoutExpired:
        print("⚠️  Timeout while killing Chrome")
        return False, "Timeout"
    except Exception as e:
        print(f"❌ Error killing Chrome: {str(e)}")
        return False, str(e)


def clear_temp_files():
    """Clear temporary files to free disk space"""
    try:
        print("🔧 Clearing temporary files...")
        
        # Clear Windows temp folders
        temp_paths = [
            os.environ.get('TEMP', 'C:\\Windows\\Temp'),
            'C:\\Windows\\Temp',
            os.path.expanduser('~\\AppData\\Local\\Temp')
        ]
        
        cleared_count = 0
        for temp_path in temp_paths:
            try:
                if os.path.exists(temp_path):
                    for file in os.listdir(temp_path):
                        try:
                            file_path = os.path.join(temp_path, file)
                            if os.path.isfile(file_path):
                                os.remove(file_path)
                                cleared_count += 1
                        except:
                            pass
            except:
                pass
        
        print(f"✅ Cleared {cleared_count} temporary files")
        return True, f"Cleared {cleared_count} temp files"
        
    except Exception as e:
        print(f"❌ Error clearing temp files: {str(e)}")
        return False, str(e)


def fix_with_permission(action_type, cpu, memory, disk):
    """
    Execute fix based on user permission
    action_type: 'PERMIT' - execute fix, 'IGNORE' - skip
    """
    try:
        if action_type == 'IGNORE':
            print("ℹ️  User chose to IGNORE this anomaly")
            return False, "User ignored"
        
        if action_type == 'PERMIT':
            print("✅ User PERMITTED auto-fix")
            results = []
            
            # Kill Chrome if memory is high
            if memory > 80:
                success, msg = kill_chrome_processes()
                results.append(msg)
            
            # Clear temp files if disk is high
            if disk > 85:
                success, msg = clear_temp_files()
                results.append(msg)
            
            # If no specific action triggered, do general cleanup
            if not results:
                if memory > 70:
                    success, msg = kill_chrome_processes()
                    results.append(msg)
                else:
                    results.append("No critical action needed")
            
            result_msg = "; ".join(results)
            print(f"✅ Fix completed: {result_msg}")
            return True, result_msg
        
        return False, f"Unknown action: {action_type}"
        
    except Exception as e:
        print(f"❌ Error in fix_with_permission: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return False, str(e)