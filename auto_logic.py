import time
import config
import state
import motor
import sensors


def doi_va_nhay_den(thoi_gian_giay, web_poll_fn=None, ap=None):
    state.dang_nhay_vat_can = True
    ket_thuc = time.ticks_add(time.ticks_ms(), int(thoi_gian_giay * 1000))
    while time.ticks_diff(ket_thuc, time.ticks_ms()) > 0:
        if state.he_thong_bat:
            state.led_trang.value(1 - state.led_trang.value())
        else:
            state.led_trang.value(0)

        if ap:
            state.cap_nhat_led_wifi(ap)
        if web_poll_fn:
            web_poll_fn()

        if not state.he_thong_bat or state.che_do != "AUTO":
            break
        time.sleep_ms(60)
    state.dang_nhay_vat_can = False


def xu_ly_tu_dong(web_poll_fn=None, ap=None):
    if not state.he_thong_bat or state.che_do != "AUTO":
        motor.stop_car()
        return

    front_dist = sensors.get_distance(ghi_log=False)

    if not state.he_thong_bat or state.che_do != "AUTO":
        state.led_trang.value(1 if state.he_thong_bat else 0)
        return

    # Duong trong -> xe di thang binh thuong, den trang sang nguyen
    if front_dist > config.NGUONG_VAT_CAN:
        state.led_trang.value(1)
        motor.forward()
        if time.ticks_diff(time.ticks_ms(), state.thoi_diem_ghi_log_cuoi) > 1500:
            state.ghi_lich_su_do(front_dist, state.goc_servo_hien_tai, "Đang đi thẳng")
            state.thoi_diem_ghi_log_cuoi = time.ticks_ms()
        time.sleep(0.04)
        return

    # Gap vat can -> ghi log va nhay den trang trong suot qua trinh ne
    print("\nPhat hien vat can: {:.1f} cm".format(front_dist))
    state.ghi_lich_su_do(front_dist, state.goc_servo_hien_tai, "Vật cản! Dừng & lùi")
    motor.stop_car("PHÁT HIỆN VẬT CẢN")
    doi_va_nhay_den(0.1, web_poll_fn, ap)

    motor.backward()
    doi_va_nhay_den(config.THOI_GIAN_LUI, web_poll_fn, ap)
    motor.stop_car("CHUẨN BỊ QUÉT 2 BÊN")
    doi_va_nhay_den(0.1, web_poll_fn, ap)

    if not state.he_thong_bat or state.che_do != "AUTO":
        motor.stop_car()
        state.led_trang.value(1 if state.he_thong_bat else 0)
        return

    nhay_fn = lambda t: doi_va_nhay_den(t, web_poll_fn, ap)

    right_dist = sensors.look_right(delay_fn=nhay_fn)
    if not state.he_thong_bat or state.che_do != "AUTO":
        motor.stop_car()
        state.led_trang.value(1 if state.he_thong_bat else 0)
        return

    left_dist = sensors.look_left(delay_fn=nhay_fn)
    if not state.he_thong_bat or state.che_do != "AUTO":
        motor.stop_car()
        state.led_trang.value(1 if state.he_thong_bat else 0)
        return

    print("Ket qua quet: phai {:.1f} cm | trai {:.1f} cm".format(right_dist, left_dist))

    if right_dist <= config.NGUONG_VAT_CAN and left_dist <= config.NGUONG_VAT_CAN:
        print("Ca hai ben deu hep - quay dau")
        state.ghi_lich_su_do(min(right_dist, left_dist), state.goc_servo_hien_tai, "Kẹt 2 bên -> Quay đầu")
        motor.turn_right(quay_dau=True)
        doi_va_nhay_den(config.THOI_GIAN_QUAY_DAU, web_poll_fn, ap)

    elif right_dist > left_dist:
        print("Ben phai rong hon - re phai")
        state.ghi_lich_su_do(right_dist, config.GOC_NHIN_PHAI, "Phải thoáng -> Rẽ phải")
        motor.turn_right()
        doi_va_nhay_den(config.THOI_GIAN_RE, web_poll_fn, ap)

    else:
        print("Ben trai rong hon - re trai")
        state.ghi_lich_su_do(left_dist, config.GOC_NHIN_TRAI, "Trái thoáng -> Rẽ trái")
        motor.turn_left()
        doi_va_nhay_den(config.THOI_GIAN_RE, web_poll_fn, ap)

    motor.stop_car("ĐANG ĐỨNG YÊN")
    doi_va_nhay_den(0.1, web_poll_fn, ap)
    sensors.set_angle(config.GOC_NHIN_THANG)

    if state.he_thong_bat:
        state.led_trang.value(1)
    print("Hoan thanh mot chu ky ne vat can.")