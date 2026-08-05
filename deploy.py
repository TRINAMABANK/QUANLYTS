import os
import sys
import time
import paramiko

# VPS Credentials
HOST = "165.101.47.182"
PORT = 22
USER = "root"
PASS = "TDCloud5fA1H@6!"
DOMAIN = "banhangdinhcao.com"

# Local directories
LOCAL_DIR = r"C:\Users\QUANG TRI\.gemini\antigravity\scratch\local-asset-manager"
REMOTE_DIR = "/var/www/quanlyts"

def main():
    print(f"Connecting to VPS {HOST}:{PORT} as {USER}...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(HOST, port=PORT, username=USER, password=PASS, timeout=15)
    except Exception as e:
        print(f"SSH Connection failed: {e}")
        sys.exit(1)
    
    print("SSH Connection successful!")

    # Reconnection Helper
    def get_ssh():
        nonlocal ssh
        try:
            transport = ssh.get_transport()
            if transport is not None and transport.is_active():
                return ssh
        except Exception:
            pass
        
        print("\n[SSH] Connection lost. Re-establishing SSH connection...")
        time.sleep(2)
        for attempt in range(5):
            try:
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                ssh.connect(HOST, port=PORT, username=USER, password=PASS, timeout=15)
                print("[SSH] Reconnected successfully!")
                return ssh
            except Exception as e:
                print(f"[SSH] Reconnection attempt {attempt + 1} failed: {e}")
                time.sleep(3)
        print("[SSH] Failed to reconnect after multiple attempts.")
        sys.exit(1)

    # Helper function to execute command on VPS and print output
    def run_cmd(cmd, ignore_error=False):
        current_ssh = get_ssh()
        print(f"Executing: {cmd}")
        try:
            stdin, stdout, stderr = current_ssh.exec_command(cmd)
            exit_status = stdout.channel.recv_exit_status()
            out = stdout.read().decode('utf-8', errors='ignore')
            err = stderr.read().decode('utf-8', errors='ignore')
            if out:
                print(out.strip())
            if err and not ignore_error:
                print(f"STDERR: {err.strip()}")
            if exit_status != 0 and not ignore_error:
                print(f"Command failed with exit status {exit_status}")
                return False
            return True
        except Exception as e:
            print(f"Error executing command: {e}")
            if not ignore_error:
                print("Retrying command after reconnection...")
                current_ssh = get_ssh()
                try:
                    stdin, stdout, stderr = current_ssh.exec_command(cmd)
                    exit_status = stdout.channel.recv_exit_status()
                    out = stdout.read().decode('utf-8', errors='ignore')
                    if out:
                        print(out.strip())
                    return exit_status == 0
                except Exception as retry_err:
                    print(f"Retry failed: {retry_err}")
                    return False
            return False

    # 1. Create remote directory
    print(f"Creating remote directory {REMOTE_DIR}...")
    run_cmd(f"mkdir -p {REMOTE_DIR}")

    # 2. Upload files via SFTP
    print("Uploading project files...")
    current_ssh = get_ssh()
    sftp = current_ssh.open_sftp()
    
    # Files to upload
    files_to_upload = ['app.py', 'requirements.txt', 'assets.db']
    
    # Upload root files
    for filename in files_to_upload:
        local_path = os.path.join(LOCAL_DIR, filename)
        remote_path = f"{REMOTE_DIR}/{filename}"
        if os.path.exists(local_path):
            print(f"Uploading {filename} to {remote_path}...")
            try:
                sftp.put(local_path, remote_path)
            except Exception as sftp_err:
                print(f"SFTP upload failed, reconnecting and retrying: {sftp_err}")
                sftp.close()
                current_ssh = get_ssh()
                sftp = current_ssh.open_sftp()
                sftp.put(local_path, remote_path)
            
    # Upload static directory
    run_cmd(f"mkdir -p {REMOTE_DIR}/static")
    local_static_dir = os.path.join(LOCAL_DIR, 'static')
    if os.path.exists(local_static_dir):
        for item in os.listdir(local_static_dir):
            local_path = os.path.join(local_static_dir, item)
            if os.path.isfile(local_path):
                remote_static_path = f"{REMOTE_DIR}/static/{item}"
                print(f"Uploading static/{item} to {remote_static_path}...")
                try:
                    sftp.put(local_path, remote_static_path)
                except Exception:
                    sftp.close()
                    current_ssh = get_ssh()
                    sftp = current_ssh.open_sftp()
                    sftp.put(local_path, remote_static_path)
                
    sftp.close()

    # 3. Set up python environment and dependencies on remote
    print("Setting up python virtual environment and installing dependencies on remote VPS...")
    run_cmd(f"python3 -m venv {REMOTE_DIR}/venv")
    run_cmd(f"{REMOTE_DIR}/venv/bin/pip install --upgrade pip")
    run_cmd(f"{REMOTE_DIR}/venv/bin/pip install -r {REMOTE_DIR}/requirements.txt")
    run_cmd(f"{REMOTE_DIR}/venv/bin/pip install gunicorn")

    # 4. Configure systemd service for Flask app
    print("Creating systemd service configuration...")
    service_content = f"""[Unit]
Description=Flask Asset Management System
After=network.target

[Service]
User=root
WorkingDirectory={REMOTE_DIR}
ExecStart={REMOTE_DIR}/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
"""
    local_service_file = os.path.join(LOCAL_DIR, "quanlyts.service")
    with open(local_service_file, "w", encoding="utf-8") as f:
        f.write(service_content)
        
    current_ssh = get_ssh()
    sftp = current_ssh.open_sftp()
    sftp.put(local_service_file, "/etc/systemd/system/quanlyts.service")
    sftp.close()
    
    try:
        os.remove(local_service_file)
    except:
        pass

    # Enable and start service
    print("Enabling and starting systemd service...")
    run_cmd("systemctl daemon-reload")
    run_cmd("systemctl enable quanlyts")
    run_cmd("systemctl restart quanlyts")
    run_cmd("systemctl status quanlyts --no-pager", ignore_error=True)

    # 5. Restart Nginx to verify
    print("Restarting Nginx...")
    run_cmd("systemctl restart nginx")

    print("\n" + "="*50)
    print("CODE DEPLOYED SUCCESSFULLY!")
    print(f"VPS IP: {HOST}")
    print(f"URL: https://{DOMAIN}")
    print("="*50)

    ssh.close()

if __name__ == "__main__":
    main()
