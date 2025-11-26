import requests
import time
import json

class TempMailClient:
    """Cliente para interagir com a API TempMail.lol"""
    
    def __init__(self, api_token=None):
        """
        Inicializa o cliente TempMail
        
        Args:
            api_token: Token de autorização (apenas para Plus/Ultra)
        """
        self.base_url = "https://api.tempmail.lol/v2"
        self.headers = {"Content-Type": "application/json"}
        
        if api_token:
            self.headers["Authorization"] = f"Bearer {api_token}"
    
    def criar_caixa_entrada(self, domain=None, prefix=None):
        """
        Cria uma nova caixa de entrada temporária
        
        Args:
            domain: Domínio personalizado (opcional)
            prefix: Prefixo do email (opcional)
            
        Returns:
            dict com 'address' e 'token'
        """
        url = f"{self.base_url}/inbox/create"
        payload = {}
        
        if domain:
            payload["domain"] = domain
        if prefix:
            payload["prefix"] = prefix
        
        response = requests.post(url, json=payload, headers=self.headers)
        
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Erro ao criar caixa de entrada: {response.text}")
    
    def buscar_emails(self, token):
        """
        Busca emails de uma caixa de entrada
        
        Args:
            token: Token da caixa de entrada
            
        Returns:
            dict com 'emails' (lista) e 'expired' (bool)
        """
        url = f"{self.base_url}/inbox"
        params = {"token": token}
        
        response = requests.get(url, params=params, headers=self.headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Erro ao buscar emails: {response.text}")
    
    def monitorar_emails(self, token, intervalo=5, max_tentativas=20):
        """
        Monitora a caixa de entrada aguardando novos emails
        
        Args:
            token: Token da caixa de entrada
            intervalo: Intervalo entre verificações (segundos)
            max_tentativas: Número máximo de tentativas
            
        Returns:
            Lista de emails recebidos
        """
        print(f"Monitorando caixa de entrada...")
        
        for tentativa in range(max_tentativas):
            resultado = self.buscar_emails(token)
            
            if resultado.get("expired"):
                print("⚠️  Caixa de entrada expirada!")
                break
            
            emails = resultado.get("emails", [])
            
            if emails:
                print(f"✅ {len(emails)} email(s) recebido(s)!")
                return emails
            
            print(f"Tentativa {tentativa + 1}/{max_tentativas} - Nenhum email ainda...")
            time.sleep(intervalo)
        
        print("Nenhum email recebido no período de monitoramento")
        return []


def exemplo_uso():
    """Exemplo de uso do cliente TempMail"""
    
    # Criar cliente (sem token para uso gratuito)
    client = TempMailClient()
    
    print("=" * 60)
    print("EXEMPLO DE USO DA API TEMPMAIL.LOL")
    print("=" * 60)
    
    # 1. Criar caixa de entrada
    print("\n1️⃣  Criando caixa de entrada temporária...")
    inbox = client.criar_caixa_entrada()
    
    email_address = inbox["address"]
    email_token = inbox["token"]
    
    print(f"✅ Caixa de entrada criada!")
    print(f"📧 Email: {email_address}")
    print(f"🔑 Token: {email_token}")
    
    # 2. Instruções para o usuário
    print("\n" + "=" * 60)
    print("AGUARDANDO EMAILS...")
    print("=" * 60)
    print(f"Envie um email de teste para: {email_address}")
    print("O sistema irá verificar novos emails a cada 5 segundos")
    print("Tempo de vida da caixa: 1 hora (plano gratuito)")
    
    # 3. Monitorar emails
    emails = client.monitorar_emails(email_token, intervalo=5, max_tentativas=20)
    
    # 4. Exibir emails recebidos
    if emails:
        print("\n" + "=" * 60)
        print("EMAILS RECEBIDOS")
        print("=" * 60)
        
        for i, email in enumerate(emails, 1):
            print(f"\n📨 Email #{i}")
            print(f"De: {email['from']}")
            print(f"Para: {email['to']}")
            print(f"Assunto: {email['subject']}")
            # Converter de milissegundos para segundos
            timestamp = email['date'] / 1000 if email['date'] > 10000000000 else email['date']
            print(f"Data: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))}")
            print(f"\nCorpo (texto):")
            print("-" * 60)
            print(email['body'] if email['body'] else "(vazio)")
            print("-" * 60)
            
            if email.get('html'):
                print("\n💡 Este email também contém versão HTML")
    
    print("\n" + "=" * 60)
    print("FIM DO EXEMPLO")
    print("=" * 60)


def exemplo_verificacao_unica():
    """Exemplo de verificação única (sem monitoramento)"""
    
    client = TempMailClient()
    
    # Criar inbox
    inbox = client.criar_caixa_entrada(prefix="teste")
    print(f"Email criado: {inbox['address']}")
    
    # Aguardar um pouco
    print("Aguardando 10 segundos...")
    time.sleep(10)
    
    # Verificar emails uma vez
    resultado = client.buscar_emails(inbox['token'])
    print(f"Emails recebidos: {len(resultado['emails'])}")
    print(f"Caixa expirada: {resultado['expired']}")


if __name__ == "__main__":
    # Executar exemplo completo
    exemplo_uso()
    
    # Ou use apenas as funções que precisa:
    # exemplo_verificacao_unica()