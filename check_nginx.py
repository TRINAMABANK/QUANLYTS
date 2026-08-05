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
            
    run("ls -la /etc/nginx/sites-enabled/")
    run("cat /etc/nginx/sites-enabled/quanlyts")
    # Let's see if there are other files in sites-enabled and read them
    stdin, stdout, stderr = ssh.exec_command("ls /etc/nginx/sites-enabled/")
    files = stdout.read().decode('utf-8').split()
    for f in files:
        if f != 'quanlyts':
            run(f"cat /etc/nginx/sites-enabled/{f}")
            
    ssh.close()

if __name__ == "__main__":
    main()
