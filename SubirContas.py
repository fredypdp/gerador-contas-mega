import json
import os
import logging
from dotenv import load_dotenv
import requests

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

# Configuração Supabase
SUPABASE_URL = "https://forfhjlkrqjpglfbiosd.supabase.co"
SUPABASE_APIKEY = os.getenv("SUPABASE_APIKEY")
SUPABASE_TABLE_CONTAS = "contas_mega"

# Arquivo JSON
JSON_FILE_CONTAS = os.path.join(os.getcwd(), 'contas.json')

if not SUPABASE_APIKEY:
    logger.error("SUPABASE_APIKEY não encontrada nas variáveis de ambiente!")
    exit(1)


def carregar_contas_json():
    """Carrega o arquivo contas.json"""
    try:
        if not os.path.exists(JSON_FILE_CONTAS):
            logger.error(f"Arquivo não encontrado: {JSON_FILE_CONTAS}")
            return []
        
        with open(JSON_FILE_CONTAS, 'r', encoding='utf-8') as f:
            contas = json.load(f)
            logger.info(f"✓ JSON carregado com {len(contas)} contas")
            return contas
    except Exception as e:
        logger.error(f"Erro ao carregar JSON: {e}")
        return []


def validar_contas(contas):
    """Valida se as contas têm os campos obrigatórios e remove duplicatas"""
    contas_validas = []
    contas_invalidas = []
    emails_vistos = {}
    duplicatas = []
    
    for i, conta in enumerate(contas, 1):
        email = conta.get('email', '').strip()
        senha = conta.get('senha', '').strip()
        
        if not email or not senha:
            logger.warning(f"[{i}] Conta inválida (faltam campos): {conta}")
            contas_invalidas.append(conta)
            continue
        
        # Verificar se o email já foi visto
        if email in emails_vistos:
            logger.warning(f"[{i}] Email duplicado encontrado: {email}")
            logger.warning(f"     Mantendo a primeira ocorrência (linha {emails_vistos[email]})")
            duplicatas.append(email)
            continue
        
        # Adicionar conta válida
        emails_vistos[email] = i
        contas_validas.append({
            'email': email,
            'senha': senha
        })
    
    logger.info(f"  → {len(contas_validas)} contas válidas")
    logger.info(f"  → {len(duplicatas)} contas duplicadas (ignoradas)")
    logger.info(f"  → {len(contas_invalidas)} contas inválidas")
    
    return contas_validas, contas_invalidas, duplicatas


def buscar_contas_existentes_supabase(emails):
    """Busca contas existentes no Supabase por email"""
    if not emails:
        return {}
    
    try:
        headers = {
            "apikey": SUPABASE_APIKEY,
            "Authorization": f"Bearer {SUPABASE_APIKEY}",
            "Content-Type": "application/json"
        }
        
        # Criar filtro OR para múltiplos emails
        email_filter = ','.join([f'"{email}"' for email in emails])
        
        url = f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE_CONTAS}?select=email,senha&email=in.({email_filter})"
        
        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )
        
        logger.debug(f"Status da busca: {response.status_code}")
        
        if response.status_code == 200:
            contas = response.json()
            if contas:
                logger.info(f"  ✓ {len(contas)} contas encontradas no Supabase")
            else:
                logger.info(f"  ✓ Nenhuma conta encontrada no Supabase (tabela vazia ou emails não existem)")
            # Criar dicionário indexado por email
            return {conta['email']: conta for conta in contas}
        elif response.status_code == 406:
            # Erro comum quando a query está mal formatada
            logger.warning(f"Erro 406 ao buscar contas. Tentando buscar todas as contas...")
            # Buscar todas e filtrar localmente
            response = requests.get(
                f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE_CONTAS}?select=email,senha",
                headers=headers,
                timeout=30
            )
            if response.status_code == 200:
                todas_contas = response.json()
                emails_set = set(emails)
                contas_filtradas = [c for c in todas_contas if c['email'] in emails_set]
                if contas_filtradas:
                    logger.info(f"  ✓ {len(contas_filtradas)} contas encontradas no Supabase")
                else:
                    logger.info(f"  ✓ Nenhuma conta encontrada no Supabase (tabela vazia)")
                return {conta['email']: conta for conta in contas_filtradas}
        else:
            logger.error(f"Erro ao buscar contas: {response.status_code} - {response.text}")
            return {}
            
    except Exception as e:
        logger.error(f"Erro ao buscar contas existentes: {e}")
        return {}


def preparar_dados_contas(contas_validas):
    """Prepara dados comparando com o que já existe no Supabase"""
    logger.info("\n📋 Preparando dados...")
    
    emails = [conta['email'] for conta in contas_validas]
    contas_existentes = buscar_contas_existentes_supabase(emails)
    
    contas_para_criar = []
    contas_para_atualizar = []
    contas_ignoradas = []
    
    for conta in contas_validas:
        email = conta['email']
        senha = conta['senha']
        
        conta_existente = contas_existentes.get(email)
        
        if conta_existente:
            # Verificar se a senha mudou
            if conta_existente.get('senha') != senha:
                contas_para_atualizar.append({
                    'email': email,
                    'senha': senha
                })
            else:
                contas_ignoradas.append(email)
        else:
            # Criar nova conta
            contas_para_criar.append({
                'email': email,
                'senha': senha
            })
    
    logger.info(f"  ✓ {len(contas_para_criar)} contas para criar")
    logger.info(f"  ✓ {len(contas_para_atualizar)} contas para atualizar")
    logger.info(f"  ✓ {len(contas_ignoradas)} contas já existentes (ignoradas)")
    
    return contas_para_criar, contas_para_atualizar, contas_ignoradas


def criar_contas_supabase(contas, tamanho_lote=50):
    """Cria contas no Supabase em lotes"""
    if not contas:
        return 0
    
    total = len(contas)
    logger.info(f"\n📤 Criando {total} contas no Supabase (lotes de {tamanho_lote})...")
    
    sucesso_total = 0
    
    for i in range(0, total, tamanho_lote):
        lote = contas[i:i + tamanho_lote]
        lote_num = (i // tamanho_lote) + 1
        total_lotes = (total + tamanho_lote - 1) // tamanho_lote
        
        try:
            headers = {
                "apikey": SUPABASE_APIKEY,
                "Authorization": f"Bearer {SUPABASE_APIKEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            }
            
            response = requests.post(
                f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE_CONTAS}",
                headers=headers,
                json=lote,
                timeout=30
            )
            
            if response.status_code in [200, 201, 204]:
                sucesso_total += len(lote)
                logger.info(f"  ✅ Lote {lote_num}/{total_lotes}: {len(lote)} contas criadas")
            else:
                logger.error(f"  ❌ Erro no lote {lote_num}: {response.status_code}")
                logger.error(f"     {response.text}")
            
        except Exception as e:
            logger.error(f"  ❌ Erro ao criar lote {lote_num}: {e}")
    
    logger.info(f"\n  ✅ Total: {sucesso_total}/{total} contas criadas")
    return sucesso_total


def atualizar_contas_supabase(contas):
    """Atualiza contas existentes no Supabase"""
    if not contas:
        return 0
    
    logger.info(f"\n📤 Atualizando {len(contas)} contas no Supabase...")
    
    sucesso = 0
    
    for conta in contas:
        try:
            headers = {
                "apikey": SUPABASE_APIKEY,
                "Authorization": f"Bearer {SUPABASE_APIKEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            }
            
            response = requests.patch(
                f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE_CONTAS}?email=eq.{conta['email']}",
                headers=headers,
                json={'senha': conta['senha']},
                timeout=10
            )
            
            if response.status_code in [200, 204]:
                sucesso += 1
                logger.info(f"  ✓ Atualizado: {conta['email']}")
            else:
                logger.error(f"  ❌ Erro ao atualizar {conta['email']}: {response.status_code}")
                logger.error(f"     {response.text}")
            
        except Exception as e:
            logger.error(f"  ❌ Erro ao atualizar conta: {e}")
    
    logger.info(f"  ✅ {sucesso}/{len(contas)} contas atualizadas")
    return sucesso


def sincronizar_contas():
    """Sincroniza as contas do JSON com o Supabase"""
    logger.info("=" * 70)
    logger.info("SINCRONIZAÇÃO CONTAS.JSON → SUPABASE")
    logger.info("=" * 70)
    
    # Carregar JSON
    contas = carregar_contas_json()
    if not contas:
        logger.error("Nenhuma conta encontrada no JSON")
        return
    
    # Validar contas
    logger.info(f"\n🔍 Validando contas...")
    contas_validas, contas_invalidas, duplicatas = validar_contas(contas)
    
    if not contas_validas:
        logger.error("Nenhuma conta válida encontrada!")
        return
    
    # Preparar dados
    contas_criar, contas_atualizar, contas_ignorar = preparar_dados_contas(contas_validas)
    
    # Enviar ao Supabase
    criados = criar_contas_supabase(contas_criar)
    atualizados = atualizar_contas_supabase(contas_atualizar)
    
    # Relatório final
    logger.info("\n" + "=" * 70)
    logger.info("SINCRONIZAÇÃO CONCLUÍDA")
    logger.info("=" * 70)
    logger.info(f"\n  Contas criadas:      {criados}")
    logger.info(f"  Contas atualizadas:  {atualizados}")
    logger.info(f"  Contas ignoradas:    {len(contas_ignorar)}")
    logger.info(f"  Contas duplicadas:   {len(duplicatas)}")
    logger.info(f"  Contas inválidas:    {len(contas_invalidas)}")
    logger.info("=" * 70)


if __name__ == "__main__":
    try:
        sincronizar_contas()
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Operação interrompida pelo usuário")
    except Exception as e:
        logger.error(f"\n\n❌ Erro fatal: {e}")