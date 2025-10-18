import re
import time
from colorama import Fore
import openpyxl
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.chrome.options import Options
import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException
import random
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.common.exceptions import NoSuchElementException
import math
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from datetime import date, timedelta
options = Options()

options.add_argument('--disable-application-cache')
options.add_argument('--disable-blink-features=AutomationControlled')
options.add_argument("--disable-cookies")
options.add_argument("--disable-extensions")
options.add_argument('--no-sandbox')
options.add_argument("--disable-extensions")
options.add_argument("start-maximized")
options.add_argument('--disable-gpu')
# options.add_argument("--headless")  
# options.add_argument("--disable-gpu")
options.add_argument("--disable-dev-shm-usage")
options.add_argument('--ignore-urlfetcher-cert-requests')
options.add_argument('--no-first-run')
options.add_argument("--disable-popup-blocking") 

# Obtener la fecha actual
hoy = date.today()

# Calcular cuántos días faltan para el próximo lunes
dias_hasta_lunes = (7 - hoy.weekday()) % 7
if dias_hasta_lunes == 0:
    dias_hasta_lunes = 7  # si hoy es lunes, ir al lunes siguiente

# Calcular fechas del lunes y martes de la próxima semana
proximo_lunes = hoy + timedelta(days=dias_hasta_lunes)
proximo_martes = proximo_lunes + timedelta(days=1)

driver = webdriver.Chrome(options=options)



#intarface to select Dates and Location
future_dates_=True
nextdays=60

location='Reykjavik'  # Pickup and dropoff location
categorie='SUV' 
Agency_to_drop=''

def first_two_days_next_weeks(days_ahead=nextdays):
    """
    Devuelve una lista con los primeros dos días (lunes y martes)
    de cada semana durante los próximos `days_ahead` días,
    en formato YYYY-MM-DD.
    """
    hoy = date.today()
    fin = hoy + timedelta(days=days_ahead)
    resultado = []

    # Calcular próximo lunes
    dias_hasta_lunes = (7 - hoy.weekday()) % 7
    if dias_hasta_lunes == 0:
        dias_hasta_lunes = 7
    proximo_lunes = hoy + timedelta(days=dias_hasta_lunes)

    # Generar lunes y martes por semana
    while proximo_lunes < fin:
        lunes = proximo_lunes.strftime("%Y-%m-%d")
        martes = (proximo_lunes + timedelta(days=1)).strftime("%Y-%m-%d")

        resultado.append((lunes, martes))
        proximo_lunes += timedelta(days=7)  # saltar a la siguiente semana

    return resultado

import calendar
def month_number_to_name(month_str):
    """
    Convierte un número de mes (string o int) en el nombre del mes en inglés.
    Ejemplo: '3' -> 'March'
    """
    try:
        month_num = int(month_str)
        if 1 <= month_num <= 12:
            return calendar.month_name[month_num]
        else:
            return "Invalid month number"
    except ValueError:
        return "Invalid input"

all_results = []
for days in first_two_days_next_weeks():
    precio, agencia, categoria = [], [], []

    link = (
        'https://guidetoiceland.is/iceland-car-rentals?dateFrom=' + days[0] +
        '%252018%253A00&dateTo=' + days[1] +
        '%252010%253A00&driverAge=45&driverCountryCode=IS&dropoffId=3d3b96f3-221c-4ab5-b753-692478dd87b6'
        '&dropoffLocationName=Reykjavik%2C%20Iceland&pickupId=3d3b96f3-221c-4ab5-b753-692478dd87b6'
        '&pickupLocationName=' + location + '%2C%20Iceland'
    )

    driver.get(link)
    descnum = 1
    while descnum == 1:
        try:
            next_button = WebDriverWait(driver, 50).until(
                EC.element_to_be_clickable((By.XPATH, '//a[@rel="next"]'))
            )
        except TimeoutException:
            descnum = 0

        page = BeautifulSoup(driver.page_source, 'html.parser')
        allcars = page.find_all('section')[0].find_all('div', class_=re.compile(r'x-115inq4'))

        for car in allcars:
            alcard = car.find('div', class_=re.compile(r'sharedSearchUtils_listCardRightColumn__'))
            try:
                pregcategoria = alcard.find_all('div', class_=re.compile(r'ListProductCard_listCardRowDescription__'))[0].find_all('div')[2].text
                if pregcategoria:
                    pregcategoria = pregcategoria.replace('Category', '').strip()
            except AttributeError:
                pregcategoria = None

            try:
                preagencia = alcard.find_all('div', class_=re.compile(r'ListProductCard_listCardHeader_'))[0].find('span').text
            except AttributeError:
                preagencia = None

            try:
                preprecio = car.find('div', class_=re.compile(r'sharedSearchUtils_listCardFooter_')).find('span').text.replace(',', '')
            except AttributeError:
                preprecio = None

            precio.append(preprecio)
            agencia.append(preagencia)
            categoria.append(pregcategoria)

        if descnum == 1:
            next_button.click()
            time.sleep(5)

    # Crear DataFrame parcial
    firstdata = pd.DataFrame({'Price': precio, 'Agency': agencia, 'Category': categoria})

    # Filtrar por tipo de vehículo y agencia
    filterdata = firstdata[firstdata['Category'] == 'SUV']
    filterdata = filterdata[filterdata['Agency'] != Agency_to_drop]
    filterdata = filterdata.reset_index(drop=True)

    # Convertir precios a numérico
    filterdata['Price'] = pd.to_numeric(filterdata['Price'], errors='coerce')

    # Agregar columnas con fechas y estadísticas
    filterdata['Month'] = month_number_to_name(days[0][5:7])
    filterdata['Day'] = days[0][8:10] + '-' + days[1][8:10]
    filterdata['max_value'] = filterdata['Price'].max()
    filterdata['min_value'] = filterdata['Price'].min()
    filterdata['avg_value'] = round(filterdata['Price'].mean(), 1)

    # Tomar solo una fila resumen
    data_to_concat = filterdata[['Month', 'Day', 'avg_value', 'min_value', 'max_value']].iloc[:1]

    # Agregar al acumulador
    all_results.append(data_to_concat)


final_df = pd.concat(all_results, ignore_index=True) 


final_df.to_excel('SUV_prices_summary.xlsx', index=False)