# Create New Mega Accounts
# saves credentials to a file called contas.json

import requests
import subprocess
import os
import time
import re
import random
import string
import json
import threading
import argparse
from faker import Faker

fake = Faker()


class MailTMClient:
    """Cliente para interagir com a API do Mail.tm"""
    
    def __init__(self):
        self.base_url = "https://api.mail.tm"
        self.token = None
        self.account_id = None
        self.email = None
        self.password = None
        
    def get_domains(self):
        """Obtém lista de domínios disponíveis"""
        try:
            response = requests.get(f"{self.base_url}/domains", timeout=10)
            if response.status_code == 200:
                domains = response.json()['hydra:member']
                return [d['domain'] for d in domains]
        except Exception as e:
            print(f"\r> Erro ao obter domínios: {e}", end="\n")
        return []
    
    def create_account(self, address, password):
        """Cria uma nova conta de email"""
        payload = {
            "address": address,
            "password": password
        }
        
        try:
            response = requests.post(f"{self.base_url}/accounts", json=payload, timeout=10)
            
            if response.status_code == 201:
                data = response.json()
                self.account_id = data['id']
                self.email = data['address']
                self.password = password
                return True
        except Exception as e:
            print(f"\r> Erro ao criar conta: {e}", end="\n")
        return False
    
    def get_token(self):
        """Obtém token de autenticação"""
        if not self.email or not self.password:
            return None
            
        payload = {
            "address": self.email,
            "password": self.password
        }
        
        try:
            response = requests.post(f"{self.base_url}/token", json=payload, timeout=10)
            
            if response.status_code == 200:
                self.token = response.json()['token']
                return self.token
        except Exception as e:
            print(f"\r> Erro ao obter token: {e}", end="\n")
        return None
    
    def get_messages(self):
        """Lista todas as mensagens da caixa de entrada"""
        if not self.token:
            return []
        
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = requests.get(f"{self.base_url}/messages", headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()['hydra:member']
        except Exception as e:
            print(f"\r> Erro ao obter mensagens: {e}", end="\n")
        return []
    
    def get_message(self, message_id):
        """Obtém detalhes de uma mensagem específica"""
        if not self.token:
            return None
        
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = requests.get(f"{self.base_url}/messages/{message_id}", headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"\r> Erro ao obter mensagem: {e}", end="\n")
        return None


# Custom function for checking if the argument is below a certain value
def check_limit(value):
    ivalue = int(value)
    if ivalue <= 8:
        return ivalue
    else:
        raise argparse.ArgumentTypeError(f"You cannot use more than 8 threads.")


# set up command line arguments
parser = argparse.ArgumentParser(description="Create New Mega Accounts")
parser.add_argument(
    "-n",
    "--number",
    type=int,
    default=3,
    help="Number of accounts to create",
)
parser.add_argument(
    "-t",
    "--threads",
    type=check_limit,
    default=None,
    help="Number of threads to use for concurrent account creation",
)
parser.add_argument(
    "-p",
    "--password",
    type=str,
    default=None,
    help="Password to use for all accounts",
)
args = parser.parse_args()

# Lock para evitar conflitos ao escrever no arquivo JSON
json_lock = threading.Lock()


def find_url(string):
    regex = r"(?i)\b((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:'\".,<>?««»""'']))"
    url = re.findall(regex, string)
    return [x[0] for x in url]


def get_random_string(length):
    """Generate a random string with a given length."""
    letters = string.ascii_lowercase + string.ascii_uppercase + string.digits
    return "".join(random.choice(letters) for _ in range(length))


def save_account_to_json(email, password):
    """Salva a conta no arquivo contas.json"""
    with json_lock:
        # Carrega contas existentes ou cria lista vazia
        if os.path.exists("contas.json"):
            with open("contas.json", "r", encoding="utf-8") as f:
                try:
                    contas = json.load(f)
                except json.JSONDecodeError:
                    contas = []
        else:
            contas = []
        
        # Adiciona nova conta
        contas.append({
            "email": email,
            "senha": password
        })
        
        # Salva de volta no arquivo
        with open("contas.json", "w", encoding="utf-8") as f:
            json.dump(contas, f, indent=4, ensure_ascii=False)


class MegaAccount:
    def __init__(self, name, password):
        self.name = name
        self.password = password
        self.mail_client = MailTMClient()

    def generate_mail(self):
        """Generate mail.tm account using API and return account credentials."""
        for attempt in range(5):
            try:
                print(f"\r> Obtendo domínios disponíveis (tentativa {attempt + 1}/5)...", end="\033[K", flush=True)
                
                # Obtém domínios disponíveis
                domains = self.mail_client.get_domains()
                
                if not domains:
                    print(f"\r> Nenhum domínio disponível. Retrying ({attempt + 1} of 5)...", end="\n")
                    sleep_time = random.randint(8, 15)
                    sleep_output = ""
                    for i in range(sleep_time):
                        sleep_output += ". "
                        print("\r" + sleep_output, end="\033[K", flush=True)
                        time.sleep(1)
                    continue
                
                # Seleciona um domínio aleatório
                domain = random.choice(domains)
                
                # Gera username e email
                username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
                email = f"{username}@{domain}"
                
                # Gera senha para a conta de email
                email_password = get_random_string(12)
                
                print(f"\r> Criando conta: {email}...", end="\033[K", flush=True)
                
                # Cria a conta
                if self.mail_client.create_account(email, email_password):
                    # Obtém token de autenticação
                    token = self.mail_client.get_token()
                    
                    if token:
                        self.email = email
                        self.email_id = self.mail_client.account_id
                        self.email_password = email_password
                        print(f"\r> Conta {email} criada com sucesso!", end="\033[K", flush=True)
                        return
                    else:
                        print(f"\r> Falha ao obter token. Retrying ({attempt + 1} of 5)...", end="\n")
                else:
                    print(f"\r> Falha ao criar conta. Retrying ({attempt + 1} of 5)...", end="\n")
                
                sleep_time = random.randint(5, 10)
                time.sleep(sleep_time)
                
            except Exception as e:
                print(f"\r> Erro: {e}. Retrying ({attempt + 1} of 5)...", end="\n")
                sleep_time = random.randint(8, 15)
                sleep_output = ""
                for i in range(sleep_time):
                    sleep_output += ". "
                    print("\r" + sleep_output, end="\033[K", flush=True)
                    time.sleep(1)
        else:
            print("\nCould not get account. You are most likely blocked from Mail.tm.")
            print("Please wait 5 minutes and try again with a lower number of accounts/threads.")
            exit()

    def get_mail(self):
        """Get the latest email from the mail.tm account using API"""
        max_attempts = 5
        for attempt in range(max_attempts):
            try:
                messages = self.mail_client.get_messages()
                
                if len(messages) == 0:
                    return None
                
                # Retorna a mensagem mais recente
                return messages[0]
                
            except Exception as e:
                print(f"\r> Could not get latest email. Retrying... (attempt {attempt + 1}/{max_attempts})", end="\n")
                time.sleep(random.randint(5, 10))
        
        return None

    def register(self):
        self.generate_mail()

        print(f"\r> [{self.email}]: Registering account...", end="\033[K", flush=True)

        # COMANDO CORRETO para megatools 1.11.3
        registration = subprocess.run(
            [
                "megatools", "reg",
                "--scripted",
                "--register",
                "--email", self.email,
                "--name", self.name,
                "--password", self.password
            ],
            capture_output=True,
            text=True
        )

        # Verifica se houve erro
        if registration.returncode != 0:
            print(f"\nERRO no registro: {registration.stderr}")
            print("Dica: Tente com VPN ou espere 10 minutos.")
            exit(1)

        self.verify_command = registration.stdout.strip()
        return self.email

    def verify(self):
        # check if there is mail
        confirm_message = None
        for i in range(5):
            confirm_message = self.get_mail()
            if confirm_message is not None:
                subject = confirm_message.get('subject', '').lower()
                if "verification required" in subject:
                    break
            print(f"\r> [{self.email}]: Waiting for verification email... ({i+1} of 5)", end="\033[K", flush=True)
            time.sleep(5)

        # get verification link
        if confirm_message is None:
            print(f"\r> [{self.email}]: Failed to verify account. There was no verification email. Please open an issue on github.", end="\033[K", flush=True)
            exit()

        # Obtém o conteúdo completo da mensagem
        message_id = confirm_message.get('id')
        full_message = self.mail_client.get_message(message_id)
        
        if not full_message:
            print(f"\r> [{self.email}]: Failed to get full message content.", end="\033[K", flush=True)
            exit()
        
        # Extrai o texto da mensagem
        text = full_message.get('text', '')
        html = full_message.get('html', [])
        
        content = text
        if isinstance(html, list):
            content += ' '.join(html)
        elif isinstance(html, str):
            content += html
        
        links = find_url(content)

        if not links:
            print(f"\r> [{self.email}]: No verification link found in email.", end="\033[K", flush=True)
            exit()

        self.verify_command = str(self.verify_command).replace("@LINK@", links[0])

        # perform verification
        verification = subprocess.run(
            self.verify_command,
            shell=True,
            capture_output=True,
            text=True
        )

        if verification.returncode != 0:
            print(f"\nERRO na verificação: {verification.stderr}")
            print("Tente rodar o comando manualmente:")
            print(self.verify_command)
            exit(1)

        if "registered successfully!" in verification.stdout.lower():
            print(f"\r> [{self.email}] Successfully registered and verified.", end="\033[K", flush=True)
            print(f"\n{self.email} - {self.password}")
            # Salva no JSON
            save_account_to_json(self.email, self.password)


def new_account():
    if args.password is None:
        password = get_random_string(random.randint(8, 14))
    else:
        password = args.password
    acc = MegaAccount(fake.name(), password)
    email = acc.register()
    print(f"\r> [{email}]: Registered. Waiting for verification email...", end="\033[K", flush=True)
    acc.verify()


if __name__ == "__main__":
    # Verifica se o arquivo JSON existe, se não cria um vazio
    if not os.path.exists("contas.json"):
        with open("contas.json", "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)
        print("Arquivo contas.json criado.")
    
    # Parse arguments and generate accounts accordingly
    if args.threads:
        print(f"Generating {args.number} accounts using {args.threads} threads.")
        threads = []
        for i in range(args.number):
            t = threading.Thread(target=new_account)
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
    else:
        print(f"Generating {args.number} accounts.")
        for _ in range(args.number):
            new_account()
    
    print("\n✓ Contas salvas em contas.json")