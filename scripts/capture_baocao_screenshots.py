# -*- coding: utf-8 -*-
"""Chụp screenshot thật từ PhoneStore cho báo cáo BTL (đúng route/selector)."""
from __future__ import annotations

import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE = "http://localhost:5077"
OUT = Path(r"C:\Users\Admin\Documents\PhoneStore\docs\baocao_figures")
OUT.mkdir(parents=True, exist_ok=True)


def shot(driver, name: str):
    path = OUT / name
    driver.save_screenshot(str(path))
    print("saved", name, path.stat().st_size, "url=", driver.current_url)


def login(driver, wait, user, pwd):
    driver.get(BASE + "/Account/Login")
    wait.until(EC.presence_of_element_located((By.ID, "Username")))
    u = driver.find_element(By.ID, "Username")
    p = driver.find_element(By.ID, "Password")
    u.clear()
    u.send_keys(user)
    p.clear()
    p.send_keys(pwd)
    driver.find_element(By.CSS_SELECTOR, "form[action*='Login'] button[type='submit']").click()
    time.sleep(1.5)


def logout(driver):
    driver.get(BASE + "/Account/Logout")
    time.sleep(0.8)


def main():
    opts = Options()
    opts.add_argument("--window-size=1400,900")
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--force-device-scale-factor=1")
    driver = webdriver.Chrome(options=opts)
    wait = WebDriverWait(driver, 20)
    try:
        # --- Guest / storefront ---
        driver.get(BASE + "/")
        time.sleep(1.2)
        shot(driver, "fig_screen_01.png")

        driver.get(BASE + "/Account/Login")
        time.sleep(0.8)
        shot(driver, "fig_screen_06.png")

        # Negative: wrong password (minh họa kiểm thử tiêu cực)
        login(driver, wait, "khachdemo", "SaiMatKhau@999")
        time.sleep(1.0)
        shot(driver, "fig_screen_14.png")

        # Guest cart → redirect login (minh họa phân quyền)
        driver.get(BASE + "/Cart")
        time.sleep(1.0)
        shot(driver, "fig_screen_15.png")

        driver.get(BASE + "/Account/Register")
        time.sleep(0.8)
        shot(driver, "fig_screen_16.png")

        # --- Customer happy path ---
        login(driver, wait, "khachdemo", "User@123")
        print("after customer login:", driver.current_url)

        driver.get(BASE + "/Product?Search=iPhone")
        time.sleep(1.0)
        shot(driver, "fig_screen_07.png")

        driver.get(BASE + "/Product?Search=zzzznoresult999")
        time.sleep(1.0)
        shot(driver, "fig_screen_17.png")

        driver.get(BASE + "/Product")
        time.sleep(1.0)
        shot(driver, "fig_screen_12.png")

        cards = driver.find_elements(By.CSS_SELECTOR, "a[href*='/Product/Details/']")
        assert cards, "No product details links"
        driver.get(cards[0].get_attribute("href"))
        time.sleep(1.2)
        shot(driver, "fig_screen_02.png")

        swatches = driver.find_elements(By.CSS_SELECTOR, ".cps-color-swatch")
        if len(swatches) >= 2:
            driver.execute_script("arguments[0].click();", swatches[1])
            time.sleep(1.0)
            shot(driver, "fig_screen_02b.png")

        btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Thêm vào giỏ hàng')]"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
        btn.click()
        time.sleep(1.2)

        driver.get(BASE + "/Cart")
        time.sleep(1.0)
        shot(driver, "fig_screen_08.png")

        driver.get(BASE + "/Order/Checkout")
        time.sleep(1.0)
        wait.until(EC.presence_of_element_located((By.ID, "HoTen")))
        for eid, val in [
            ("HoTen", "Nguyen Van Demo"),
            ("SDT", "0912345678"),
            ("DiaChi", "123 Cau Giay, Ha Noi"),
        ]:
            el = driver.find_element(By.ID, eid)
            el.clear()
            el.send_keys(val)
        Select(driver.find_element(By.ID, "checkoutShippingZone")).select_by_value("Urban")
        cod = driver.find_element(By.CSS_SELECTOR, "input[name='PaymentMethod'][value='COD']")
        driver.execute_script("arguments[0].click();", cod)
        shot(driver, "fig_screen_03.png")

        submit = driver.find_element(By.CSS_SELECTOR, "#checkout-form button[type='submit']")
        driver.execute_script("arguments[0].click();", submit)
        time.sleep(2.0)
        shot(driver, "fig_screen_09.png")

        driver.get(BASE + "/Order/MyOrders")
        time.sleep(1.0)
        shot(driver, "fig_screen_05.png")

        # Checkout lại với VnPay → demo payment (minh họa cổng thanh toán)
        driver.get(BASE + "/Product")
        time.sleep(0.8)
        cards = driver.find_elements(By.CSS_SELECTOR, "a[href*='/Product/Details/']")
        if cards:
            driver.get(cards[0].get_attribute("href"))
            time.sleep(1.0)
            try:
                btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(.,'Thêm vào giỏ hàng')]")
                    )
                )
                driver.execute_script("arguments[0].click();", btn)
                time.sleep(1.0)
            except Exception:
                pass
        driver.get(BASE + "/Order/Checkout")
        time.sleep(1.0)
        try:
            wait.until(EC.presence_of_element_located((By.ID, "HoTen")))
            for eid, val in [
                ("HoTen", "Nguyen Van Demo"),
                ("SDT", "0912345678"),
                ("DiaChi", "123 Cau Giay, Ha Noi"),
            ]:
                el = driver.find_element(By.ID, eid)
                el.clear()
                el.send_keys(val)
            Select(driver.find_element(By.ID, "checkoutShippingZone")).select_by_value("Urban")
            vnp = driver.find_element(By.CSS_SELECTOR, "input[name='PaymentMethod'][value='VnPay']")
            driver.execute_script("arguments[0].click();", vnp)
            shot(driver, "fig_screen_18.png")
            submit = driver.find_element(By.CSS_SELECTOR, "#checkout-form button[type='submit']")
            driver.execute_script("arguments[0].click();", submit)
            time.sleep(2.0)
            shot(driver, "fig_screen_13.png")
        except Exception as ex:
            print("VnPay/demo shot skip:", ex)
            driver.get(BASE + "/Payment/Demo")
            time.sleep(1.0)
            shot(driver, "fig_screen_13.png")

        # Chính sách / tin tức
        for path, name in [
            ("/Home/ShippingPolicy", "fig_screen_19.png"),
            ("/Home/News", "fig_screen_20.png"),
        ]:
            try:
                driver.get(BASE + path)
                time.sleep(1.0)
                shot(driver, name)
            except Exception as ex:
                print("skip", name, ex)

        logout(driver)

        # --- Admin ---
        login(driver, wait, "admin", "Admin@123")
        print("after admin login:", driver.current_url)
        driver.get(BASE + "/Admin")
        time.sleep(1.2)
        shot(driver, "fig_screen_04.png")

        for path, name in [
            ("/Admin/OrdersList", "fig_screen_10.png"),
            ("/Admin/ProductList", "fig_screen_11.png"),
            ("/Admin/VoucherList", "fig_screen_21.png"),
        ]:
            driver.get(BASE + path)
            time.sleep(1.0)
            shot(driver, name)

        logout(driver)

        # --- Staff: bị chặn AdminOnly (minh họa phân quyền) ---
        login(driver, wait, "staff", "Staff@123")
        driver.get(BASE + "/Admin/VoucherList")
        time.sleep(1.2)
        shot(driver, "fig_screen_22.png")

        driver.get(BASE + "/Admin/ProductList")
        time.sleep(1.0)
        shot(driver, "fig_screen_23.png")

        print("DONE")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
