from machine import Pin, PWM
import config
import state

ENA = PWM(Pin(config.ENA_PIN), freq=1000)
ENB = PWM(Pin(config.ENB_PIN), freq=1000)

IN1 = Pin(config.IN1_PIN, Pin.OUT)
IN2 = Pin(config.IN2_PIN, Pin.OUT)
IN3 = Pin(config.IN3_PIN, Pin.OUT)
IN4 = Pin(config.IN4_PIN, Pin.OUT)


def stop_car(trang_thai="ĐANG ĐỨNG YÊN"):
    ENA.duty_u16(0)
    ENB.duty_u16(0)
    IN1.value(0)
    IN2.value(0)
    IN3.value(0)
    IN4.value(0)
    state.trang_thai_xe = trang_thai if state.he_thong_bat else "HỆ THỐNG ĐANG TẮT (OFF)"


def forward():
    if not state.he_thong_bat:
        return
    ENA.duty_u16(config.TOC_DO_THANG)
    ENB.duty_u16(config.TOC_DO_THANG)
    IN1.value(0)
    IN2.value(1)
    IN3.value(0)
    IN4.value(1)
    state.trang_thai_xe = "ĐANG ĐI THẲNG"


def backward():
    if not state.he_thong_bat:
        return
    ENA.duty_u16(config.TOC_DO_THANG)
    ENB.duty_u16(config.TOC_DO_THANG)
    IN1.value(1)
    IN2.value(0)
    IN3.value(1)
    IN4.value(0)
    state.trang_thai_xe = "ĐANG ĐI LÙI"


def turn_left():
    if not state.he_thong_bat:
        return
    ENA.duty_u16(config.TOC_DO_RE)
    ENB.duty_u16(config.TOC_DO_RE)
    IN1.value(1)
    IN2.value(0)
    IN3.value(0)
    IN4.value(1)
    state.trang_thai_xe = "ĐANG RẼ TRÁI"


def turn_right(quay_dau=False):
    if not state.he_thong_bat:
        return
    ENA.duty_u16(config.TOC_DO_RE)
    ENB.duty_u16(config.TOC_DO_RE)
    IN1.value(0)
    IN2.value(1)
    IN3.value(1)
    IN4.value(0)
    state.trang_thai_xe = "ĐANG QUAY ĐẦU 180°" if quay_dau else "ĐANG RẼ PHẢI"