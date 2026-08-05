import paramiko

HOST = "165.101.47.182"
PORT = 22
USER = "root"
PASS = "TDCloud5fA1H@6!"

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, port=PORT, username=USER, password=PASS, timeout=15)
    
    def run(cmd):
        print(f"--- Running: {cmd} ---")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        if out:
            print(out)
        if err:
            print(f"ERROR: {err}")
            
    run("find /var/www -name app.py")
    run("find / -name app.py")
    run("ls -la /var/www")
    ssh.close()

if __name__ == "__main__":
    main()
