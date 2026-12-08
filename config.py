# ================= CAU HINH WI-FI PHAT TU XE =================
WIFI_SSID = "Ket_Noi_Xe"
WIFI_PASSWORD = "12345678"

# ================= KHAI BAO CHAN GPIO =================
# Den LED hien thi trang thai
LED_WIFI_PIN = 2     # Den D2 xanh co san tren ESP32: bao ket noi Wi-Fi
LED_TRANG_PIN = 4    # Den trang gan ngoai (chan D4): bao xe chay / vat can

# Servo SG90
SERVO_PIN = 23

# Cam bien sieu am HC-SR04
TRIG_PIN = 18
ECHO_PIN = 19

# L298N - Kenh A (2 banh ben trai)
ENA_PIN = 27
IN1_PIN = 26
IN2_PIN = 25

# L298N - Kenh B (2 banh ben phai)
ENB_PIN = 13
IN3_PIN = 33
IN4_PIN = 32

# ================= THONG SO VAN HANH =================
GOC_NHIN_THANG = 90
GOC_NHIN_PHAI = 150
GOC_NHIN_TRAI = 30

TOC_DO_THANG = 26000        # ~40% PWM, vua toc do cho nguon Pin 3S
TOC_DO_RE = 38000           # ~58% PWM, du luc xoay tai cho

NGUONG_VAT_CAN = 30         # Khoang cach phanh tranh vat can (cm)
THOI_GIAN_LUI = 0.35        # Thoi gian lui dem (giay)
THOI_GIAN_RE = 0.45         # Thoi gian re ~90 do
THOI_GIAN_QUAY_DAU = 0.90   # Thoi gian quay dau 180 do khi bi ket
KHOANG_CACH_MAX = 200       # Gia tri mac dinh khi duong trong

MANUAL_TIMEOUT_MS = 700     # Tu dong dung xe neu mat ket noi qua 0.7s