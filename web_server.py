import network
import socket
import json
import time
import config
import state
import motor
import sensors

# Khoi tao Wi-Fi AP phat tu xe
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid=config.WIFI_SSID, password=config.WIFI_PASSWORD, authmode=3)

print("WiFi da khoi dong:", config.WIFI_SSID)
print("Mat khau:", config.WIFI_PASSWORD)
print("Dia chi IP:", ap.ifconfig()[0])

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(3)
server.settimeout(0.03)


def send_response(conn, body, content_type="text/plain; charset=utf-8", status="200 OK"):
    if isinstance(body, str):
        body = body.encode("utf-8")
    header = (
        "HTTP/1.1 {}\r\n".format(status)
        + "Content-Type: {}\r\n".format(content_type)
        + "Content-Length: {}\r\n".format(len(body))
        + "Connection: close\r\n\r\n"
    )
    conn.sendall(header.encode("utf-8") + body)


def send_html_file(conn):
    try:
        with open("web_ui.html", "rb") as f:
            body = f.read()
        send_response(conn, body, "text/html; charset=utf-8")
    except OSError:
        send_response(conn, "Loi: Chua nap file web_ui.html len ESP32!", status="500 Internal Server Error")


def handle_one_web_request():
    try:
        conn, addr = server.accept()
    except OSError:
        return

    try:
        conn.settimeout(0.5)
        request = conn.recv(1024).decode("utf-8", "ignore")
        if not request:
            return

        request_line = request.split("\r\n", 1)[0]
        parts = request_line.split(" ")
        if len(parts) < 2:
            send_response(conn, "Bad Request", status="400 Bad Request")
            return

        full_url = parts[1]
        path = full_url.split("?", 1)[0]
        query = full_url.split("?", 1)[1] if "?" in full_url else ""

        if path == "/":
            send_html_file(conn)

        elif path == "/telemetry":
            payload = json.dumps({
                "power": state.he_thong_bat,
                "mode": state.che_do,
                "action": state.trang_thai_xe,
                "dist": state.khoang_cach_hien_tai,
                "servo": state.goc_servo_hien_tai,
                "blink": state.dang_nhay_vat_can,
                "logs": state.lich_su_do
            })
            send_response(conn, payload, "application/json; charset=utf-8")

        elif path == "/power":
            if "state=off" in query:
                state.he_thong_bat = False
                state.che_do = "MANUAL"
                state.lenh_thu_cong = "S"
                motor.stop_car("HỆ THỐNG ĐANG TẮT (OFF)")
                state.led_trang.value(0)
            else:
                state.he_thong_bat = True
                motor.stop_car("ĐANG ĐỨNG YÊN")
                state.led_trang.value(1)
            send_response(conn, "OK")

        elif path == "/forward":
            if state.he_thong_bat:
                state.che_do = "MANUAL"
                state.lenh_thu_cong = "F"
                state.thoi_diem_lenh_cuoi = time.ticks_ms()
                motor.forward()
            send_response(conn, "OK")

        elif path == "/backward":
            if state.he_thong_bat:
                state.che_do = "MANUAL"
                state.lenh_thu_cong = "B"
                state.thoi_diem_lenh_cuoi = time.ticks_ms()
                motor.backward()
            send_response(conn, "OK")

        elif path == "/left":
            if state.he_thong_bat:
                state.che_do = "MANUAL"
                state.lenh_thu_cong = "L"
                state.thoi_diem_lenh_cuoi = time.ticks_ms()
                motor.turn_left()
            send_response(conn, "OK")

        elif path == "/right":
            if state.he_thong_bat:
                state.che_do = "MANUAL"
                state.lenh_thu_cong = "R"
                state.thoi_diem_lenh_cuoi = time.ticks_ms()
                motor.turn_right()
            send_response(conn, "OK")

        elif path == "/stop":
            state.che_do = "MANUAL"
            state.lenh_thu_cong = "S"
            motor.stop_car("ĐANG ĐỨNG YÊN")
            send_response(conn, "OK")

        elif path == "/auto":
            if state.he_thong_bat:
                state.che_do = "AUTO"
                state.lenh_thu_cong = "S"
                motor.stop_car("CHUẨN BỊ TỰ HÀNH")
                sensors.set_angle(config.GOC_NHIN_THANG)
                print("\nBAT CHE DO TU DONG NE VAT CAN")
            send_response(conn, "AUTO")

        elif path == "/manual":
            state.che_do = "MANUAL"
            state.lenh_thu_cong = "S"
            motor.stop_car("ĐANG ĐỨNG YÊN")
            sensors.set_angle(config.GOC_NHIN_THANG)
            if state.he_thong_bat:
                state.led_trang.value(1)
            print("\nTAT CHE DO TU DONG - VE THU CONG")
            send_response(conn, "MANUAL")

        elif path == "/measure":
            if state.he_thong_bat:
                sensors.get_distance(ghi_log=True, nhan_log="Đo thủ công")
            send_response(conn, "OK")

        elif path == "/servo":
            if state.he_thong_bat and "angle=" in query:
                try:
                    angle_str = query.split("angle=", 1)[1].split("&", 1)[0]
                    angle = max(0, min(180, int(angle_str)))
                    sensors.set_angle(angle)
                except ValueError:
                    pass
            send_response(conn, "OK")

        elif path == "/clear_log":
            state.xoa_lich_su_do()
            send_response(conn, "OK")

        elif path == "/status":
            send_response(conn, state.che_do)

        else:
            send_response(conn, "Not Found", status="404 Not Found")

    except Exception as err:
        print("Loi xu ly yeu cau web:", err)
    finally:
        try:
            conn.close()
        except Exception:
            pass


def close_server():
    try:
        server.close()
    except Exception:
        pass
    try:
        ap.active(False)
    except Exception:
        pass