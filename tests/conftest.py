import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import pathlib
import pytest_html
import os
import re
from datetime import datetime


target = pathlib.Path('reports/screens')
target.mkdir(parents=True, exist_ok=True)

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    if report.when in ('setup', 'call') and report.failed:
        driver = getattr(item, 'driver', None)
        if driver: 
            fecha_hora = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre = re.sub(r'[^\w-]', '_', item.name)
            file_name = target / f"{nombre}_{fecha_hora}.png"
            
            driver.save_screenshot(str(file_name)) 

            extras = getattr(report, 'extras', [])
            extras.append(pytest_html.extras.image(driver.get_screenshot_as_base64(), 'screenshot'))
            report.extras = extras

@pytest.fixture
def driver(request):
    opciones = webdriver.ChromeOptions()
    opciones.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    if os.environ.get("CI"):
        opciones.add_argument("--headless=new")
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
        opciones.add_argument("--window-size=1920,1080")
    service = Service()
    driver = webdriver.Chrome(service=service, options=opciones)
    if not os.environ.get("CI"):
        driver.maximize_window()
    driver.implicitly_wait(5)
    request.node.driver = driver
    yield driver
    driver.quit()