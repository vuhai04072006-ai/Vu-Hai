import time
import config
import state
import motor
import sensors
import auto_logic
import web_server

# Khoi tao trang thai ban dau
motor.stop_car("ĐANG ĐỨNG YÊN")
sensors.set_angle(config.GOC_NHIN_THANG)
state.led_wifi.value(0)
state.led_trang.value(1)
time.sleep(0.3)
sensors.get_distance(ghi_log=True, nhan_log="Khởi động hệ thống")

print("Web server san sang.")
print("Ket noi Wi-Fi '{}' va mo http://{}".format(config.WIFI_SSID, web_server.ap.ifconfig()[0]))

try:
    while True:
        state.cap_nhat_led_wifi(web_server.ap)
        web_server.handle_one_web_request()

        if not state.he_thong_bat:
            motor.stop_car("HỆ THỐNG ĐANG TẮT (OFF)")
            state.led_trang.value(0)
            time.sleep_ms(20)
            continue

        # Neu dang dieu khien thu cong ma mat heartbeat, tu dong dung
        if state.che_do == "MANUAL" and state.lenh_thu_cong != "S":
            if time.ticks_diff(time.ticks_ms(), state.thoi_diem_lenh_cuoi) > config.MANUAL_TIMEOUT_MS:
                state.lenh_thu_cong = "S"
                motor.stop_car("ĐANG ĐỨNG YÊN")
                print("Mat tin hieu dieu khien - xe da dung an toan.")

        # Che do tu dong
        if state.che_do == "AUTO":
            auto_logic.xu_ly_tu_dong(web_server.handle_one_web_request, web_server.ap)
        else:
            state.led_trang.value(1)
            if time.ticks_diff(time.ticks_ms(), state.thoi_diem_do_cuoi) > 450:
                kc_ht = sensors.get_distance(ghi_log=False)
                if time.ticks_diff(time.ticks_ms(), state.thoi_diem_ghi_log_cuoi) > 2500:
                    state.ghi_lich_su_do(kc_ht, state.goc_servo_hien_tai, state.trang_thai_xe)
                    state.thoi_diem_ghi_log_cuoi = time.ticks_ms()
            time.sleep_ms(5)

except KeyboardInterrupt:
    print("\nDung chuong trinh.")

finally:
    motor.stop_car("ĐÃ TẮT CHƯƠNG TRÌNH")
    state.led_wifi.value(0)
    state.led_trang.value(0)
    web_server.close_server()
    print("Da tat dong co, tat LED va dong Wi-Fi.")