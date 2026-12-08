from machine import Pin
import time
import config

# Khoi tao 2 den LED (thuan Digital Pin.OUT, khong dung PWM)
led_wifi = Pin(config.LED_WIFI_PIN, Pin.OUT)
led_trang = Pin(config.LED_TRANG_PIN, Pin.OUT)

# Bien trang thai dung chung cho toan bo he thong
he_thong_bat = True
che_do = "MANUAL"
lenh_thu_cong = "S"
thoi_diem_lenh_cuoi = time.ticks_ms()

trang_thai_xe = "ĐANG ĐỨNG YÊN"
goc_servo_hien_tai = config.GOC_NHIN_THANG
khoang_cach_hien_tai = 200.0
dang_nhay_vat_can = False

lich_su_do = []
so_lan_do = 0
thoi_diem_do_cuoi = 0
thoi_diem_ghi_log_cuoi = 0


def ghi_lich_su_do(kc, goc, ghi_chu):
    global so_lan_do, lich_su_do
    so_lan_do += 1
    lich_su_do.insert(0, {
        "id": so_lan_do,
        "goc": goc,
        "kc": round(kc, 1),
        "note": ghi_chu
    })
    if len(lich_su_do) > 15:
        lich_su_do.pop()


def xoa_lich_su_do():
    global lich_su_do, so_lan_do
    lich_su_do = []
    so_lan_do = 0


def cap_nhat_led_wifi(ap):
    led_wifi.value(1 if ap.isconnected() else 0)