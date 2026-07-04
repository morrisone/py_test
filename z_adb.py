from z_log import *
from z_const import *

class adbusb:

    def __init__(self):
        super().__init__()

    @staticmethod
    def run_as_admin():
        """
        以管理员权限重新启动当前脚本
        """
        # 获取当前脚本的绝对路径
        script = os.path.abspath(sys.argv[0])
        prints(f"当前脚本路径: {script}")
        # 通过 runas 命令以管理员权限重新启动 Python 解释器
        os.system(f'runas /user:administrator "{sys.executable} {script}"')

    # 检查当前是否有设备连接
    @staticmethod
    def has_devices(islog=True):
        """
        检查当前是否有设备连接
        :param islog: 是否打印日志
        """
        try:
            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            devices = adb.device_list()
            if not devices:
                if islog: prints("没有检测到ADB连接的设备。请确保设备已连接并启用USB调试。")
                return False
            if islog: prints("当前已连接的设备:")
            for p_device in devices:
                if islog: prints(f"-- 设备: {p_device.serial}")
            return True
        except Exception as e:
            if islog: prints(f"adb连接失败: {e}", is_show_msg_box=True)
            return False

    # 截屏
    @staticmethod
    def screen_shot(p_serial, png_name, pc_dir):
        """
        截屏

        :param p_serial: 手机序列号
        :param png_name: 图片名称 222.png
        :param pc_dir: 要存到本地的哪个目录
        """

        p_serial = del_special_dot(p_serial)
        png_name = del_special_dot(png_name)
        png_name = png_name if png_name else f"截图_{nowtime('-')}.png"

        if p_serial is None:
            prints("设备序列号不能为空", is_show_msg_box=True)
        else:
            # 启动adb服务
            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            dev = adb.device(p_serial)
            # 获取屏幕id(避免有的手机有2块以上的屏幕, 默认第一个是主屏)
            id_info = dev.shell("dumpsys SurfaceFlinger --display-id")
            id_params = id_info.split(" ")
            display_id = id_params[id_params.index("Display") + 1]
            # 存放截图的目录 /storage/emulated/0/Android/data/com.hamedata.marstek/files/applog/shot
            png_path = f"/storage/emulated/0/Android/data/com.hamedata.marstek/files/applog/shot/{png_name}"
            # 开始创建目录并截图  (原始指令: adb shell mkdir -p /sdcard/0testshot)
            os.system(f"adb -s {p_serial} shell screencap -d {display_id} -p {png_path}")  # 保存到手机 (原始指令: adb shell -d 34322132234 screencap -p /x/xx/xxx.png)
            # shell命令导出到pc (此处必须使用subprocess.run 或者 os.system, 否则 dev.shell 或者 dev.sync.pull 因为权限不够)
            sleep(1.5)
            os.system(f"adb -s {p_serial} pull {png_path} {pc_dir}\\{png_name}")
            prints(f"截图已保存到: {pc_dir}\\{png_name}")

    # 检查指定设备是否连接
    @staticmethod
    def is_device_connect(p_serial, islog=True):
        """
        检查指定设备是否连接

        :param p_serial: 手机序列号
        :param islog: 是否打印日志
        """
        adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
        if not adbusb.has_devices(islog):
            if islog: prints("当前无任何设备未连接", is_show_msg_box=True)
            return False
        try:
            p_device = adb.device(p_serial)
            if not p_device:
                if islog: prints(f"设备{p_serial}未连接", is_show_msg_box=True)
                return False
            else:
                if islog: prints(f"设备{p_serial}已连接")
                return True
        except Exception as e:
            if islog: prints(f"设备{p_serial}连接失败: {e}", is_show_msg_box=True)
            return False

    # 获取所有已经连接的设备
    @staticmethod
    def get_all_connect_devices():
        """
        获取所有已经连接的设备
        :return: 返回所有已连接设备的序列号列表
        """
        adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
        devices = adb.device_list()
        prints("当前已通过adb连接的设备:")
        for p_device in devices: prints(f"-- 设备: {p_device.serial}")
        return [p_dev.serial for p_dev in devices]

    @staticmethod
    def restart_adb():
        """
        重启adb服务
        """
        adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
        adb.server_kill()
        prints("adb 服务已停止")
        time.sleep(2)
        version = adb.server_version()
        prints(f"adb 服务已重新启动，版本号: {version}")

    @staticmethod
    def get_phone_info(p_serial):
        """
        获取手机信息

        :param p_serial: 手机序列号
        """
        if adbusb.is_device_connect(p_serial, False):
            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            dev = adb.device(p_serial)
            # 获取手机信息
            brand = dev.shell("getprop ro.product.brand").strip()
            model = dev.shell("getprop ro.product.model").strip()
            version = dev.shell("getprop ro.build.version.release").strip()
            sdk = dev.shell("getprop ro.build.version.sdk").strip()
            # 内存大小
            mem_info = dev.shell("cat /proc/meminfo")
            mem_info_list = mem_info.split("\n")
            total_mem = mem_info_list[0].split(":")[1].strip()
            free_mem = mem_info_list[1].split(":")[1].strip()
            aviable_mem = mem_info_list[2].split(":")[1].strip()
            # 提取 total_mem 和 free_mem 的数字部分
            total_mem = turnKB_MB_GB(int(total_mem.split(" ")[0]) * 1024)
            free_mem = turnKB_MB_GB(int(free_mem.split(" ")[0]) * 1024)
            aviable_mem = turnKB_MB_GB(int(aviable_mem.split(" ")[0]) * 1024)

            # 手机品牌, 手机型号, 系统版本, SDK版本, 总内存, 可用内存, 空闲内存
            return f"序列号={p_serial}, 手机品牌={brand}, 手机型号={model}, 系统版本={version}, SDK版本={sdk}, 总内存={total_mem}, 可用内存={aviable_mem}, 空闲内存={free_mem}"

        return '无权限获取到手机信息'

    @staticmethod
    def adb_light_screen(p_serial):
        """
        亮屏

        :param p_serial: 手机序列号
        """
        if adbusb.is_device_connect(p_serial, False):
            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            dev = adb.device(p_serial)
            # 屏幕亮屏
            dev.shell("input keyevent 224")
            dev.shell("settings put system screen_brightness 127")

    @staticmethod
    def get_bt_info(p_serial):
        """
        获取蓝牙信息

        :param p_serial: 手机序列号
        """
        try:
            # 调用 adb shell dumpsys bluetooth_manager 获取蓝牙信息
            if not adbusb.is_device_connect(p_serial, False):
                return "未连接usb", None
            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            dev = adb.device(p_serial)
            result = dev.shell(f"dumpsys bluetooth_manager")

            # 初始化结果字典
            bluetooth_info = {BLE_INFO_ENABLED: None, BLE_INFO_STATE: None, BLE_INFO_ADDRESS: None, BLE_INFO_NAME: None, BLE_INFO_TIME_SINCE_ENABLED: None}

            # 使用正则表达式提取需要的信息
            enabled_match = re.search(r"enabled:\s*(\w+)", result)
            state_match = re.search(r"state:\s*(\w+)", result)
            address_match = re.search(r"address:\s*([\w:]+)", result)
            name_match = re.search(r"name:\s*(.+)", result)
            time_since_enabled_match = re.search(r"time since enabled:\s*(.+)", result)

            # 将匹配到的结果存入字典
            if enabled_match:
                bluetooth_info[BLE_INFO_ENABLED] = enabled_match.group(1)
            if state_match:
                bluetooth_info[BLE_INFO_STATE] = state_match.group(1)
            if address_match:
                bluetooth_info[BLE_INFO_ADDRESS] = address_match.group(1)
            if name_match:
                bluetooth_info[BLE_INFO_NAME] = name_match.group(1)
            if time_since_enabled_match:
                bluetooth_info[BLE_INFO_TIME_SINCE_ENABLED] = time_since_enabled_match.group(1)

            return "获取到当前蓝牙信息", bluetooth_info
        except:
            return "未获取到当前蓝牙信息", None

    @staticmethod
    def get_wifi_info(p_serial):
        """
        获取WIFI信息

        :param p_serial: 手机序列号
        """
        try:
            # 调用 adb shell dumpsys bluetooth_manager 获取蓝牙信息
            if not adbusb.is_device_connect(p_serial, False):
                return "未连接usb", None

            adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
            dev = adb.device(p_serial)
            result = dev.shell(f"cmd wifi status")

            # 初始化字典并提取 Wi-Fi 是否启用和是否连接
            wifi_info = {'enable': 'Wifi is enabled' in result, 'connected': 'Wifi is connected to' in result}

            def safe_search(pattern, info_text, default=None):
                match = re.search(pattern, info_text)
                return match.group(1) if match else default

            # 如果 Wi-Fi 已启用并且已连接，提取详细的连接信息
            if wifi_info['enable'] and wifi_info['connected']:
                wifi_info.update({  #
                    WIFI_SSID: safe_search(r'SSID: "(.*?)"', result),  #
                    WIFI_BSSID: safe_search(r'BSSID: ([0-9a-f:]+)', result),  #
                    WIFI_MAC: safe_search(r'MAC: ([0-9a-f:]+)', result),  #
                    WIFI_SECURITY_TYPE: safe_search(r'Security type: (\d+)', result),  #
                    WIFI_SUPPLICANT_STATE: safe_search(r'Supplicant state: (\w+)', result),  #
                    WIFI_STANDARD: safe_search(r'Wi-Fi standard: (\d+)', result),  #
                    WIFI_RSSI: int(safe_search(r'RSSI: (-?\d+)', result, default="0")),  #
                    WIFI_LINK_SPEED: "%sMbps" % safe_search(r'Link speed: (\d+)', result),  #
                    WIFI_TX_LINK_SPEED: "%sMbps" % safe_search(r'Tx Link speed: (\d+)', result),  #
                    WIFI_MAX_SUPPORTED_TX_LINK_SPEED: "%sMbps" % safe_search(r'Max Supported Tx Link speed: (\d+)', result),  #
                    WIFI_RX_LINK_SPEED: "%sMbps" % safe_search(r'Rx Link speed: (\d+)', result),  #
                    WIFI_MAX_SUPPORTED_RX_LINK_SPEED: "%sMbps" % safe_search(r'Max Supported Rx Link speed: (\d+)', result),  #
                    WIFI_FREQUENCY: "%sMHz" % safe_search(r'Frequency: (\d+)', result),  #
                    WIFI_NET_ID: safe_search(r'Net ID: (\d+)', result),  #
                    WIFI_METERED_HINT: safe_search(r'Metered hint: (\w+)', result),  #
                    WIFI_SCORE: safe_search(r'score: (\d+)', result),  #
                    WIFI_CARRIER_MERGED: safe_search(r'CarrierMerged: (\w+)', result),  #
                    WIFI_SUBSCRIPTION_ID: safe_search(r'SubscriptionId: (-?\d+)', result),  #
                    WIFI_IS_PRIMARY: safe_search(r'IsPrimary: (\d+)', result),  #
                    WIFI_SUCCESSFUL_TX_PACKETS: safe_search(r'successfulTxPackets: (\d+)', result),  #
                    WIFI_SUCCESSFUL_TX_PACKETS_PER_SECOND: safe_search(r'successfulTxPacketsPerSecond: ([\d\.E\-]+)', result),  #
                    WIFI_RETRIED_TX_PACKETS: safe_search(r'retriedTxPackets: (\d+)', result),  #
                    WIFI_RETRIED_TX_PACKETS_PER_SECOND: safe_search(r'retriedTxPacketsPerSecond: ([\d\.E\-]+)', result),  #
                    WIFI_LOST_TX_PACKETS: safe_search(r'lostTxPackets: (\d+)', result),  #
                    WIFI_LOST_TX_PACKETS_PER_SECOND: safe_search(r'lostTxPacketsPerSecond: ([\d\.E\-]+)', result),  #
                    WIFI_SUCCESSFUL_RX_PACKETS: safe_search(r'successfulRxPackets: (\d+)', result),  #
                    WIFI_SUCCESSFUL_RX_PACKETS_PER_SECOND: safe_search(r'successfulRxPacketsPerSecond: ([\d\.E\-]+)', result)  #
                })
                return "获取到当前WIFI信息", wifi_info

            else:
                return "未获取到WIFI信息", None

        except Exception as e:
            return "未获取到WIFI信息", None

    @staticmethod
    def del_dir(p_serial, p_pkgname, p_phonedir):
        """
        使用 adb 删除 Android 设备上的指定目录及其内容。

        Args:
            p_serial (str): 手机序列号。
            p_pkgname (str): 应用的包名，例如 "com.hamedata.marstek"。
            p_phonedir (str): 子目录名，默认是 "applog"。
        """
        try:
            # 构建完整路径
            directory_path = f"/storage/emulated/0/Android/data/{p_pkgname}/files/{p_phonedir}"
            # 删除目录及其内容
            delete_command = f"adb -s {p_serial} shell rm -rf {directory_path}"
            prints(f"正在执行清空指令: {delete_command}")  # 调试打印
            result = os.system(delete_command)
            # 检查删除结果
            if result != 0:
                prints(f"清空applog失败: {directory_path}")
            prints(f"清空applog成功: {directory_path}")
        except Exception as e:
            prints(f"清空applog失败: {str(e)}")

    @staticmethod
    def export_files(p_serial, p_pkgname, p_outdir, p_phonedir):
        """
        使用 adb 将 Android 设备中的指定目录文件导出到 PC 本地目录，只导出文件，不包含目录。

        Args:
            p_serial (str): 手机序列号。
            p_pkgname (str): 应用的包名，例如 "com.hamedata.marstek"。
            p_outdir (str): 本地导出目录路径，例如 "C:\\exported_files\\"。
            p_phonedir (str): 需要导出的手机目录名，例如 "applog"。

        Returns:
            None
        """
        try:
            # 构建 Android 设备路径
            android_directory = f"/storage/emulated/0/Android/data/{p_pkgname}/files/{p_phonedir}"
            # 确保本地导出目录存在
            if not os.path.exists(p_outdir):
                os.makedirs(p_outdir)

            # 列出 Android 设备目录中的文件
            list_command = f"adb -s {p_serial} shell ls {android_directory}"
            prints(f"列举所有日志文件...")
            result = subprocess.run(list_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            # 检查命令是否成功
            if result.returncode != 0:
                prints(f"列举文件失败: {result.stderr.strip()}")
                return

            # 获取文件列表
            files = result.stdout.strip().splitlines()
            prints(f"开始导出: {len(files)} 个文件")

            # 遍历文件并逐一导出
            for file_name in files:
                # 如果不是txt文件则跳过
                if not file_name.endswith(".txt"): continue
                try:
                    source_file = f"{android_directory}/{file_name}"
                    pull_command = f"adb -s {p_serial} pull {source_file} {p_outdir}"
                    prints(f"正在导出: {file_name}")
                    pull_result = os.system(pull_command)
                    if pull_result != 0:
                        prints(f"导出失败: {file_name}")
                    else:
                        prints(f"导出成功: {file_name}")
                except Exception as e:
                    prints(f"导出[{file_name}]错误: {e}")
                    pass

            prints(f"所有文件导出完毕到: {p_outdir}")

        except Exception as e:
            prints(f"导出错误: {e}")

    import subprocess
    @staticmethod
    def read_file(p_serial, p_filename, p_pkgname):
        """
        使用 ADB 读取 Android 设备上 /storage/emulated/0/Android/data/<包名>/files/ 下的文件内容。
        这个作为平时调试使用, 工程中应该用不上.

        Args:
            p_serial (str): 手机序列号。
            p_filename (str): 要读取的文件名（含路径，如 "applog/log_con.txt"）。
            p_pkgname (str): 应用的包名。

        Returns:
            str: 文件内容，若文件不存在或读取失败则抛出异常。
        """
        try:
            # 构建文件路径
            p_filepath = f"/storage/emulated/0/Android/data/{p_pkgname}/files/{p_filename}"
            print('读取路径: ', '[', p_serial, ']', p_filepath)

            # 执行 adb shell 命令读取文件内容
            result = subprocess.run(  #
                ["adb", "-s", p_serial, "shell", "cat", p_filepath],  #
                stdout=subprocess.PIPE,  #
                stderr=subprocess.PIPE,  #
                universal_newlines=True,  #
                encoding="utf-8"  # 设置编码为 UTF-8 (必须)
            )

            # 检查是否成功读取
            if result.returncode != 0:
                prints(f"读取错误: {result.stderr.strip()}")

            rc = result.stdout.strip()
            print(rc)
            return rc

        except Exception as e:
            prints(f"读取失败: {str(e)}")

if __name__ == '__main__':
    adbusb.screen_shot(p_serial='7t55jn7p9dsoxslv', png_name='2025.png',
                       pc_dir=r'C:\Users\Hame\Desktop\222')  #     # adbusb.has_devices()  #     # adbusb.restart_adb()  #     # adbusb.get_all_connect_devices()  #     # adbusb.get_phone_info("R5CT92RM7VT")  #     # print(adbusb.get_bt_info("R5CT92RM7VT"))  #     # print(adbusb.get_wifi_info("7t55jn7p9dsoxslv"))  #  #     # /storage/emulated/0/Android/data/com.hamedata.marstek/files/applog/log_con.txt  #  #     # adbusb.del_dir(p_serial='7t55jn7p9dsoxslv', p_pkgname='com.hamedata.marstek', sub_directory='applog')  #  #     # adbusb.export_files(p_serial='7t55jn7p9dsoxslv',  #  #     #                     p_pkgname='com.hamedata.marstek',  #  #     #                     local_output_dir=r'D:\soft\project\py\test\report\20241113102919_7t55jn7p9dsoxslv_ACCP-0001_0_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\app_log',  #  #     #                     sub_directory='applog')  #  #  #     # sleep(2)  #  #     # adbusb.read_file(  #  #     #     p_serial='7t55jn7p9dsoxslv',  #  #     #     p_filename='applog/log_con.txt',  #  #     #     p_pkgname='com.hamedata.marstek')  #  #  #     print('ok')
pass
