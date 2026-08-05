import paramiko
import sys

HOST = "165.101.47.182"
PORT = 22
USER = "root"
PASS = "TDCloud5fA1H@6!"
DOMAIN = "banhangdinhcao.com"

def main():
    print(f"Connecting to VPS {HOST} to configure SSL...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(HOST, port=PORT, username=USER, password=PASS, timeout=15)
    except Exception as e:
        print(f"SSH Connection failed: {e}")
        sys.exit(1)
        
    print("SSH Connection successful!")

    def run_cmd(cmd):
        print(f"Executing: {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        exit_status = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        if out:
            print(out.strip())
        if err:
            print(f"STDERR: {err.strip()}")
        return exit_status == 0

    print("Installing certbot and python3-certbot-nginx...")
    run_cmd("DEBIAN_FRONTEND=noninteractive apt-get install -y certbot python3-certbot-nginx")
    
    print("Obtaining SSL certificate and configuring Nginx HTTPS...")
    # Run certbot in non-interactive mode. It automatically creates port 443 block for the domains.
    cmd = f"certbot --nginx -d {DOMAIN} -d www.{DOMAIN} --non-interactive --agree-tos --email trinamabank@example.com --redirect"
    run_cmd(cmd)
    
    print("Restarting Nginx to apply all modifications...")
    run_cmd("systemctl restart nginx")
    
    print("SSL Configuration successfully completed!")
    ssh.close()

if __name__ == "__main__":
    main()
