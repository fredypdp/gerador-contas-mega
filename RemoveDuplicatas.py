import json
from collections import Counter

def remover_duplicatas_email(arquivo_entrada='contas.json', arquivo_saida='contas_sem_duplicatas.json'):
    """
    Remove contas duplicadas mantendo apenas uma por email.
    A primeira ocorrência de cada email é mantida.
    """
    try:
        # Ler o arquivo JSON
        with open(arquivo_entrada, 'r', encoding='utf-8') as f:
            contas = json.load(f)
        
        # Verificar se é uma lista
        if not isinstance(contas, list):
            print("Erro: O arquivo JSON deve conter um array de objetos")
            return
        
        # Dicionário para rastrear emails únicos e suas ocorrências
        emails_vistos = {}
        contas_unicas = []
        emails_duplicados = []
        
        # Contador para rastrear quantas vezes cada email aparece
        contador_emails = Counter()
        
        # Contar todas as ocorrências
        for conta in contas:
            email = conta.get('email', '').lower().strip()
            if email:
                contador_emails[email] += 1
        
        # Processar cada conta
        for conta in contas:
            email = conta.get('email', '').lower().strip()
            
            if email and email not in emails_vistos:
                emails_vistos[email] = True
                contas_unicas.append(conta)
            else:
                if email:
                    emails_duplicados.append(email)
        
        # Salvar o arquivo limpo
        with open(arquivo_saida, 'w', encoding='utf-8') as f:
            json.dump(contas_unicas, f, ensure_ascii=False, indent=2)
        
        # Gerar relatório resumido
        print("=" * 70)
        print("RELATORIO DE REMOCAO DE DUPLICATAS")
        print("=" * 70)
        print(f"\nArquivo de entrada: {arquivo_entrada}")
        print(f"Arquivo de saida: {arquivo_saida}")
        print(f"\nESTATISTICAS GERAIS:")
        print(f"   - Total de contas no arquivo original: {len(contas)}")
        print(f"   - Contas unicas mantidas: {len(contas_unicas)}")
        print(f"   - Duplicatas removidas: {len(emails_duplicados)}")
        print(f"   - Emails unicos: {len(emails_vistos)}")
        
        # Contar emails com duplicatas
        emails_com_duplicatas = sum(1 for count in contador_emails.values() if count > 1)
        
        if emails_com_duplicatas > 0:
            print(f"   - Emails que tinham duplicatas: {emails_com_duplicatas}")
        
        # Verificar contas sem email
        contas_sem_email = sum(1 for conta in contas if not conta.get('email', '').strip())
        if contas_sem_email > 0:
            print(f"\nAtencao: {contas_sem_email} conta(s) sem email foram ignoradas")
        
        print("\n" + "=" * 70)
        print("Processamento concluido com sucesso!")
        print("=" * 70)
        
    except FileNotFoundError:
        print(f"Erro: Arquivo '{arquivo_entrada}' nao encontrado")
    except json.JSONDecodeError:
        print("Erro: Arquivo JSON invalido")
    except Exception as e:
        print(f"Erro: {e}")

# Executar
if __name__ == "__main__":
    remover_duplicatas_email()