# -*- coding: utf-8 -*-
import subprocess
import time
import os

tar_path = "outputs/ce_deploy.tar.gz"
print(f"[*] Iniciando upload de {tar_path} ({os.path.getsize(tar_path)/(1024*1024):.2f} MB)...")
t0 = time.time()

# 1. Upload via SSH pipe (evita hangs de SFTP no OpenSSH do Windows)
with open(tar_path, "rb") as f:
    p = subprocess.Popen(["ssh", "homelab", "cat > /tmp/ce_deploy.tar.gz"], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = p.communicate(timeout=60)

if p.returncode != 0:
    print("[ERRO SSH UPLOAD]:", stderr.decode("utf-8", errors="ignore"))
    exit(1)

print(f"[OK] Upload via SSH pipe concluído em {time.time()-t0:.1f}s!")

# 2. Descompactar e ajustar permissões
t1 = time.time()
ssh_cmd = [
    "ssh", "-o", "ConnectTimeout=10", "homelab",
    "sudo tar -xzf /tmp/ce_deploy.tar.gz -C /var/www/ce/ && "
    "sudo chown -R www-data:www-data /var/www/ce/ && "
    "rm -f /tmp/ce_deploy.tar.gz && "
    "echo DEPLOY_SUCCESS"
]
res_ssh = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=30)
print(res_ssh.stdout.strip())
if res_ssh.stderr:
    print("[STDERR]:", res_ssh.stderr.strip())

print(f"[OK] Extração e permissões ajustadas em {time.time()-t1:.1f}s!")
print(f"[TOTAL] Deploy finalizado com sucesso em {time.time()-t0:.1f}s!")
