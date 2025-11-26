# Create New Mega Accounts with TempMail.lol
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


class TempMailClient:
    """Cliente para interagir com a API do TempMail.lol"""
    
    def __init__(self):
        self.base_url = "https://api.tempmail.lol/v2"
        self.email = None
        self.token = None
        
    def create_inbox(self, domain=None, prefix=None):
        """
        Cria uma nova caixa de entrada temporária
        
        Args:
            domain: Domínio personalizado (opcional)
            prefix: Prefixo do email (opcional)
            
        Returns:
            bool: True se criado com sucesso
        """
        url = f"{self.base_url}/inbox/create"
        headers = {"Content-Type": "application/json"}
        payload = {}
        
        if domain:
            payload["domain"] = domain
        if prefix:
            payload["prefix"] = prefix
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 201:
                data = response.json()
                self.email = data['address']
                self.token = data['token']
                return True
        except Exception as e:
            print(f"\r> Erro ao criar inbox: {e}", end="\n")
        
        return False
    
    def get_emails(self):
        """
        Busca emails da caixa de entrada
        
        Returns:
            list: Lista de emails ou lista vazia
        """
        if not self.token:
            return []
        
        url = f"{self.base_url}/inbox"
        params = {"token": self.token}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Verifica se a caixa está expirada
                if data.get('expired', False):
                    print(f"\r> ⚠️  Caixa de entrada expirada!", end="\n")
                    return []
                
                return data.get('emails', [])
        except Exception as e:
            print(f"\r> Erro ao buscar emails: {e}", end="\n")
        
        return []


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
        self.mail_client = TempMailClient()

    def generate_mail(self):
        """Generate TempMail.lol account and return account credentials."""
        for attempt in range(5):
            try:
                print(f"\r> Criando email temporário (tentativa {attempt + 1}/5)...", end="\033[K", flush=True)
                
                # Cria inbox com TempMail.lol (não precisa de domínio ou prefix, será aleatório)
                if self.mail_client.create_inbox():
                    self.email = self.mail_client.email
                    print(f"\r> Email {self.email} criado com sucesso!", end="\033[K", flush=True)
                    return
                else:
                    print(f"\r> Falha ao criar email. Retrying ({attempt + 1} of 5)...", end="\n")
                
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
            print("\nCould not create email account. Please try again later.")
            exit()

    def get_mail(self):
        """Get the latest email from the TempMail.lol account"""
        max_attempts = 5
        for attempt in range(max_attempts):
            try:
                emails = self.mail_client.get_emails()
                
                if len(emails) == 0:
                    return None
                
                # Retorna o email mais recente (primeiro da lista)
                return emails[0]
                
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
        for i in range(10):  # Aumentado para 10 tentativas (50 segundos no total)
            print(f"\r> [{self.email}]: Waiting for verification email... ({i+1} of 10)", end="\033[K", flush=True)
            
            # Buscar todos os emails
            all_emails = self.mail_client.get_emails()
            
            if all_emails:
                # Procura pelo email de verificação
                for email in all_emails:
                    subject = email.get('subject', '').lower()
                    if "verification required" in subject or "verify" in subject or "mega" in subject:
                        confirm_message = email
                        break
                
                if confirm_message:
                    break
            
            time.sleep(5)

        # get verification link
        if confirm_message is None:
            print(f"\r> [{self.email}]: Failed to verify account. There was no verification email.", end="\033[K", flush=True)
            exit()

        # Extrai o conteúdo do email
        body = confirm_message.get('body', '')
        html = confirm_message.get('html', '')
        
        # Combina texto e HTML para buscar o link
        content = body + ' ' + (html if html else '')
        
        links = find_url(content)

        if not links:
            print(f"\r> [{self.email}]: No verification link found in email.", end="\033[K", flush=True)
            print(f"Subject: {confirm_message.get('subject')}")
            print(f"Body preview: {body[:200]}")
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
    
    print("\n✅ Contas salvas em contas.json")