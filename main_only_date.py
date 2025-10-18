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



first_days_to_week=True
location='Reykjavik'  # Pickup and dropoff location
categorie='SUV' 
Agency_to_drop=''
if first_days_to_week:
     pickup_date=proximo_lunes.strftime('%Y-%m-%d')  
     dropoff_date=proximo_martes.strftime('%Y-%m-%d')  
else:   
     
     pickup_date='2025-10-17'  # Pickup just edit here if you want another date
     dropoff_date='2025-10-20'  # Dropoff just edit here if you want another date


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
    
link='https://guidetoiceland.is/iceland-car-rentals?dateFrom='+pickup_date+'%252018%253A00&dateTo='+dropoff_date+'%252010%253A00&driverAge=45&driverCountryCode=IS&dropoffId=3d3b96f3-221c-4ab5-b753-692478dd87b6&dropoffLocationName=Reykjavik%2C%20Iceland&pickupId=3d3b96f3-221c-4ab5-b753-692478dd87b6&pickupLocationName='+location+'%2C%20Iceland'


driver.get(link)    

precio=[]
agencia=[]
categoria=[]
descnum=1
while descnum==1:
    try:
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//a[@rel="next"]')))
    except TimeoutException:
        descnum=0
    page=BeautifulSoup(driver.page_source,'html.parser')
    allcars=page.find_all('section')[0].find_all('div', class_=re.compile(r'x-115inq4'))
    for car in allcars:
        alcard=car.find('div', class_=re.compile(r'sharedSearchUtils_listCardRightColumn__'))
    
        try:
           pregcategoria=alcard.find_all('div',class_=re.compile(r'ListProductCard_listCardRowDescription__'))[0].find_all('div')[2].text
           if pregcategoria:
               pregcategoria=pregcategoria.replace('Category','').strip()
               
        except AttributeError:
            pregcategoria=None
        try:
            preagencia=car.find('div', class_=re.compile(r'sharedSearchUtils_listCardRightColumn__')).find_all('div',class_=re.compile(r'ListProductCard_listCardHeader_'))[0].find('span').text
        except AttributeError:
            preagencia=None
        try:
            preprecio=car.find('div',class_=re.compile(r'sharedSearchUtils_listCardFooter_')).find('span').text.replace(',','')
        except AttributeError:
            preprecio=None
        precio.append(preprecio)
        agencia.append(preagencia)
        categoria.append(pregcategoria)
    if descnum==1:
        next_button.click()
        time.sleep(5)
firstdata = pd.DataFrame({'Price': precio, 'Agency': agencia, 'Category': categoria})

# Filtrar por tipo de vehículo y agencia
filterdata = firstdata[firstdata['Category'] == 'SUV']
filterdata = filterdata[filterdata['Agency'] != Agency_to_drop]
filterdata = filterdata.reset_index(drop=True)

# Convertir precios a numérico
filterdata['Price'] = pd.to_numeric(filterdata['Price'], errors='coerce')

# Agregar columnas con fechas y estadísticas
filterdata['Month'] = month_number_to_name(pickup_date[5:7])
filterdata['Day'] = pickup_date[8:10] + '-' + dropoff_date[8:10]
filterdata['max_value'] = filterdata['Price'].max()
filterdata['min_value'] = filterdata['Price'].min()
filterdata['avg_value'] = round(filterdata['Price'].mean(), 1)
final_df=filterdata[['Month', 'Day', 'avg_value', 'min_value', 'max_value']].iloc[:1]

final_df.to_excel('SUV_unique_period_date.xlsx', index=False)