from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import csv
from datetime import datetime
import time

chrome_options = Options()
chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")

servico = Service(ChromeDriverManager().install())
navegador = webdriver.Chrome(service=servico, options=chrome_options)
time.sleep(5)

print('Abrindo o painel do INMET...')
navegador.get('https://inmet.gov.br')
time.sleep(10)

try:
    navegador.find_element(By.CLASS_NAME, "btn-accept").click()
    print('Aviso de cookies fechado com sucesso!!!')
except:
    print('Aviso de cookies nao apareceu ou ja estava fechado !!!')

time.sleep(5)
botao_capitais = navegador.find_element(By.LINK_TEXT, 'Previsão do Tempo para Capitais')
botao_capitais.click()
time.sleep(30)

try:
    iframe = navegador.find_element(By.TAG_NAME, "iframe")
    navegador.switch_to.frame(iframe)
except:
    print('Iframe nao encontrado')

botao_sao_luis = WebDriverWait(navegador, 15).until(
    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'São Luís')]"))
)
navegador.execute_script("arguments[0].click();", botao_sao_luis)
time.sleep(10)

pasta_destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dados_clima_sao_luis')
os.makedirs(pasta_destino, exist_ok=True)
print(f'A pasta foi criada em {pasta_destino}')

def pegar_valor_campo(nome_campo):
    try:
        elemento = navegador.find_element(By.XPATH, f"//div[@id = 'São-Luís']//div[@class = 'item' and contains(.,'{nome_campo}')]/font")
        valor = elemento.get_attribute('textContent').strip()
        return valor
    except:
        return 'N/A'

temp_minima = pegar_valor_campo('Temperatura Mínima')
temp_maxima = pegar_valor_campo('Temperatura Máxima')
umidade_minima = pegar_valor_campo('Umidade Mínima')
umidade_maxima = pegar_valor_campo('Umidade Máxima')
titulo = navegador.find_element(By.XPATH, "//*[contains(text(),'São Luís, MA')]").text

print('DEBUG temp_minima:', repr(temp_minima))
print('DEBUG temp_maxima:', repr(temp_maxima))
print('DEBUG umidade_minima:', repr(umidade_minima))
print('DEBUG umidade_maxima:', repr(umidade_maxima))

dados = {
    'data coleta': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
    'titulo_pagina': titulo,
    'temp_minima': temp_minima,
    'temp_maxima': temp_maxima,
    'umidade_minima': umidade_minima,
    'umidade_maxima': umidade_maxima
}

caminho_arquivo = os.path.join(pasta_destino, 'clima_sao_luis.csv')
arquivo_existe = os.path.isfile(caminho_arquivo)
data_ja_existe = False

if arquivo_existe:
    with open(caminho_arquivo, mode='r', newline='', encoding='utf-8') as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            if linha['titulo_pagina'] == dados['titulo_pagina']:
                data_ja_existe = True
                break

if data_ja_existe:
    print(f'Dados de {dados["titulo_pagina"]} ja foram coletados hoje nada foi salvo.')
else:
    with open(caminho_arquivo, mode='a', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=dados.keys())
        if not arquivo_existe:
            escritor.writeheader()
        escritor.writerow(dados)
    print(f'Dados salvos em : {caminho_arquivo}')

time.sleep(5)
navegador.quit()