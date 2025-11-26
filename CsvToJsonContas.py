import csv
import json

def csv_para_json(arquivo_csv, arquivo_json):
    """
    Converte um arquivo CSV em JSON, extraindo as colunas 'email' e 'senha'.
    
    Args:
        arquivo_csv (str): Caminho do arquivo CSV de entrada
        arquivo_json (str): Caminho do arquivo JSON de saída
    """
    dados = []
    
    try:
        # Ler o arquivo CSV
        with open(arquivo_csv, 'r', encoding='utf-8') as csv_file:
            leitor_csv = csv.DictReader(csv_file)
            
            # Extrair apenas email e senha de cada linha
            for linha in leitor_csv:
                if 'email' in linha and 'senha' in linha:
                    dados.append({
                        'email': linha['email'],
                        'senha': linha['senha']
                    })
        
        # Escrever o arquivo JSON
        with open(arquivo_json, 'w', encoding='utf-8') as json_file:
            json.dump(dados, json_file, ensure_ascii=False, indent=2)
        
        print(f"✓ Conversão concluída! {len(dados)} registros salvos em '{arquivo_json}'")
        
    except FileNotFoundError:
        print(f"✗ Erro: Arquivo '{arquivo_csv}' não encontrado.")
    except KeyError as e:
        print(f"✗ Erro: Coluna {e} não encontrada no CSV.")
    except Exception as e:
        print(f"✗ Erro ao processar arquivo: {e}")

# Exemplo de uso
if __name__ == "__main__":
    # Substitua pelos nomes dos seus arquivos
    arquivo_entrada = "contas_mega_rows.csv"
    arquivo_saida = "contas.json"
    
    csv_para_json(arquivo_entrada, arquivo_saida)