from z_zimport import *
from enum import Enum

KEY_JSONC_IS_ENABLE = "is_enable" # 是否启用
KEY_JSONC_PHONE_SERIAL = "phone_serial" # 手机序列号
KEY_JSONC_DEV_BAUDRATE = "dev_baudrate" # 设备波特率
KEY_JSONC_APP_PKG = "app_pkg" # APP包名
KEY_JSONC_APP_VER = "app_ver" # APP版本
KEY_JSONC_DEV_BIG_VER = "dev_big_ver" # 设备大包版本
KEY_JSONC_DEV_SMALL_VER = "dev_small_ver" # 设备小包版本
KEY_JSONC_PORTS_INFO = "ports_info" # 端口信息
KEY_JSONC_DEV_IS_USE = "is_use" # 是否监听该端口
KEY_JSONC_DEV_NAME = "dev_name" # 设备名称
KEY_JSONC_DEV_PORT = "dev_port" # 连接到PC的端口号
KEY_JSONC_DEV_SERIAL_CMD = "serial_cmd" # 设备串口命令
KEY_JSONC_LOG_ROOT_DIR = "root_log" # 日志录屏报告存放路径
KEY_JSONC_LOG_TEST_DIR = "test_log" # 测试日志目录
KEY_JSONC_LOG_APP_DIR = "app_log" # APP日志目录
KEY_JSONC_LOG_DEV_DIR = "dev_log" # 设备日志目录
KEY_JSONC_LOG_PATCH_DIR = "patch_log" # 补丁日志目录
KEY_JSONC_LOG_RECORD_DIR = "record_log" # 录屏日志目录
KEY_JSONC_LOG_REPORT_DIR = "report_log" # 报告日志目录
KEY_JSONC_LOG_SHOT_DIR = "shot_log" # 截图日志目录

BLE_INFO_ENABLED = "enabled"
BLE_INFO_STATE = "state"
BLE_INFO_ADDRESS = "address"
BLE_INFO_NAME = "name"
BLE_INFO_TIME_SINCE_ENABLED = "time_since_enabled"

WIFI_SSID = "SSID"
WIFI_BSSID = "BSSID"
WIFI_MAC = "MAC"
WIFI_SECURITY_TYPE = "Security type"
WIFI_SUPPLICANT_STATE = "Supplicant state"
WIFI_STANDARD = "Wi-Fi standard"
WIFI_RSSI = "RSSI"
WIFI_LINK_SPEED = "Link speed"
WIFI_TX_LINK_SPEED = "Tx Link speed"
WIFI_MAX_SUPPORTED_TX_LINK_SPEED = "Max Supported Tx Link speed"
WIFI_RX_LINK_SPEED = "Rx Link speed"
WIFI_MAX_SUPPORTED_RX_LINK_SPEED = "Max Supported Rx Link speed"
WIFI_FREQUENCY = "Frequency"
WIFI_NET_ID = "Net ID"
WIFI_METERED_HINT = "Metered hint"
WIFI_SCORE = "score"
WIFI_CARRIER_MERGED = "CarrierMerged"
WIFI_SUBSCRIPTION_ID = "SubscriptionId"
WIFI_IS_PRIMARY = "IsPrimary"
WIFI_SUCCESSFUL_TX_PACKETS = "successfulTxPackets"
WIFI_SUCCESSFUL_TX_PACKETS_PER_SECOND = "successfulTxPacketsPerSecond"
WIFI_RETRIED_TX_PACKETS = "retriedTxPackets"
WIFI_RETRIED_TX_PACKETS_PER_SECOND = "retriedTxPacketsPerSecond"
WIFI_LOST_TX_PACKETS = "lostTxPackets"
WIFI_LOST_TX_PACKETS_PER_SECOND = "lostTxPacketsPerSecond"
WIFI_SUCCESSFUL_RX_PACKETS = "successfulRxPackets"
WIFI_SUCCESSFUL_RX_PACKETS_PER_SECOND = "successfulRxPacketsPerSecond"

SERIAL_INFO_BAUDRATE = 'baudrate'
SERIAL_INFO_LOG_PATH = 'log_path'
SERIAL_INFO_OBJ = 'serial_obj'
SERIAL_INFO_IS_OPEN = 'is_open'
SERIAL_INFO_IS_READING = 'is_reading'

CV_BOUNDS= 'bounds' # 边界关键字(如果修改这里, 请同步修改z_xpath中的bounds)
CV_EXPECT_PNGS = 'expect_pngs' # 待识别图片关键字(如果修改这里, 请同步修改z_xpath中的expect_pngs)

CASE_BLE_TIP1 = '1==始终未能找到指定的设备'
CASE_BLE_TIP2 = '2==连接时间过长'
CASE_BLE_TIP3 = '3==连接失败,设备丢失'

CASE_BLE_TIP4 = '1==检测到蓝牙断连'
CASE_BLE_TIP5 = '2==未找到蓝牙状态图标'
CASE_BLE_TIP6 = '3==检测蓝牙状态发生异常'

class LogMode(Enum):
    APPEND = 1
    OVERRIDE = 2

class ConnState(Enum):
    SAME = 1 # 相同
    UNSAME = 2 # 不相同
    UNFIND = 3 # 未找到
    EXP = 4 # 异常
