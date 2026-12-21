# -*- coding: utf-8 -*-
import subprocess
import time
import os

print("[*] Empacotando e enviando index.html e ceara_macro.json para homelab...")
t0 = time.time()

with open("outputs/ce_update.tar.gz", "rb") as f:
    tar_data = f.read()

cmd = [
    "ssh", "homelab",
    "cat > /tmp/ce_update.tar.gz && "
    "sudo tar -xzf /tmp/ce_update.tar.gz -C /var/www/ce/ && "
    "sudo chown -R www-data:www-data /var/www/ce/ && "
    "rm -f /tmp/ce_update.tar.gz && "
    "echo DEPLOY_SUCCESS"
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
stdout, stderr = proc.communicate(input=tar_data)

print(stdout.decode().strip())
if stderr:
    print("STDERR:", stderr.decode().strip())

print(f"Deploy concluído em {time.time()-t0:.2f}s!")
