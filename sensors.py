from machine import Pin, PWM, time_pulse_us
import time
import config
import state

servo = PWM(Pin(config.SERVO_PIN), freq=50)
trig = Pin(config.TRIG_PIN, Pin.OUT)
echo = Pin(config.ECHO_PIN, Pin.IN)


def set_angle(goc):
    goc = max(0, min(180, int(goc)))
    state.goc_servo_hien_tai = goc
    duty = int(1638 + (goc / 180.0) * (8192 - 1638))
    servo.duty_u16(duty)


def _do_1_lan():
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    try:
        us = time_pulse_us(echo, 1, 25000)
        if us > 0:
            kc = (us * 0.0343) / 2
            if 2.0 <= kc <= 400.0:
                return kc
    except Exception as err:
        print("Loi doc HC-SR04:", err)

    return config.KHOANG_CACH_MAX


def get_distance(ghi_log=False, nhan_log=""):
    ds = []
    for _ in range(3):
        ds.append(_do_1_lan())
        time.sleep_ms(8)
    ds.sort()
    kc = ds[1]
    state.khoang_cach_hien_tai = round(kc, 1)
    state.thoi_diem_do_cuoi = time.ticks_ms()

    if ghi_log:
        if not nhan_log:
            nhan_log = "Vật cản (<30cm)" if kc <= config.NGUONG_VAT_CAN else "Đường thoáng"
        state.ghi_lich_su_do(kc, state.goc_servo_hien_tai, nhan_log)
    return kc


def look_right(delay_fn=None):
    state.trang_thai_xe = "QUÉT VẬT CẢN BÊN PHẢI"
    set_angle(config.GOC_NHIN_PHAI)
    delay_fn(0.35) if delay_fn else time.sleep(0.35)

    d = get_distance(ghi_log=True, nhan_log="Quét phải")
    print("[>] Phai: {:.1f} cm".format(d))

    set_angle(config.GOC_NHIN_THANG)
    delay_fn(0.2) if delay_fn else time.sleep(0.2)
    return d


def look_left(delay_fn=None):
    state.trang_thai_xe = "QUÉT VẬT CẢN BÊN TRÁI"
    set_angle(config.GOC_NHIN_TRAI)
    delay_fn(0.35) if delay_fn else time.sleep(0.35)

    d = get_distance(ghi_log=True, nhan_log="Quét trái")
    print("[<] Trai: {:.1f} cm".format(d))

    set_angle(config.GOC_NHIN_THANG)
    delay_fn(0.2) if delay_fn else time.sleep(0.2)
    return d