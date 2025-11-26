# Mantenha as contas Mega ativas
# O Mega exclui contas inativas
# Lê as credenciais de um arquivo chamado contas.json
# Execute isso uma vez por mês para garantir (você vai esquecer, então configure um timer systemd ou cron)

import json
import subprocess
import time


def main():
    with open("contas.json", encoding="utf-8") as jsonfile:
        contas = json.load(jsonfile)
    
    # Contadores para o relatório
    total_contas = 0
    sucessos = 0
    erros = 0
    invalidas = 0
    contas_com_erro = []
    
    for conta in contas:
        if not conta:
            continue

        total_contas += 1

        # JSON Format
        # [{"email": "example@mail.com", "senha": "password123"}, ...]
        time.sleep(1)

        email = conta.get("email", "").strip()
        senha = conta.get("senha", "").strip()

        if not email or not senha:
            print(f"\r> Conta inválida: {conta}", end="\033[K\n", flush=True)
            invalidas += 1
            continue

        # login
        login = subprocess.run(
            [
                "megatools",
                "ls",
                "-u",
                email,
                "-p",
                senha,
            ],
            universal_newlines=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        
        if "/Root" in login.stdout:
            print(f"\r> [{email}]: Login realizado com sucesso", end="\033[K\n", flush=True)
            sucessos += 1
        else:
            print(f"\r> [{email}]: ERRO", end="\033[K\n", flush=True)
            erros += 1
            contas_com_erro.append(email)
    
    # Relatório final
    print("\n" + "="*60)
    print("RELATÓRIO FINAL")
    print("="*60)
    print(f"Total de contas processadas: {total_contas}")
    print(f"✓ Logins bem-sucedidos: {sucessos}")
    print(f"✗ Logins com erro: {erros}")
    print(f"⚠ Contas inválidas: {invalidas}")
    print(f"Taxa de sucesso: {(sucessos/total_contas*100) if total_contas > 0 else 0:.1f}%")
    
    if contas_com_erro:
        print("\nContas com erro:")
        for email in contas_com_erro:
            print(f"  - {email}")
    
    print("="*60)


if __name__ == "__main__":
    main()