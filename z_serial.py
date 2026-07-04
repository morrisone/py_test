import serial

from z_zimport import *
from z_const import *
import serial.tools.list_ports
import time
from z_const import *
from typing import List  # python 3.7 不支持 list

from z_log import *

PERIOD = 5

class SerialLog:

    def __init__(self, patch_log_path=None):
        super().__init__()
        self.patch_log_path = self._create_patch_dir_file(patch_log_path)  # 创建脚本目录以及文件
        self.serial_infos = {}  # {'COM9':{boundrate1, log_path1, serial_obj1, True, True}},...}
        self.cur_cfg_size = 0

    def open(self, serial_dict, period=PERIOD):
        """
        打开串口

        :param serial_dict: # 外部传入的原始串口配置字典
                    'COM9':[boundrate1, log_path1],
                    'COM10':[boundrate2, log_path2],
                    ...
        :param period:  打开串口的间隔时间
        :return ::

                serial_infos: {
                    'COM9': {
                        'baudrate': '921600', # 波特率
                        'log_path': 'D:/report/serial_com9_2021-07-07-11-11-11.txt', # 串口日志路径
                        'serial_obj': serial.Serial, # 串口对象
                        'is_open': True, # 是否开启
                        'is_reading':True # 是否正在读取
                    }
                }
        """
        self.cur_cfg_size = len(serial_dict)
        threads_created = []  # 串口创建线程列表
        open_serials = []  # 已经打开的串口列表
        if serial_dict is None or len(serial_dict) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return
        try:
            # 初始化serial_info
            self.serial_infos.clear()
            print("开始串口1")
            for port, value in serial_dict.items():
                self.serial_infos[port] = {SERIAL_INFO_BAUDRATE: value[0],  #
                                           SERIAL_INFO_LOG_PATH: value[1],  #
                                           SERIAL_INFO_OBJ: None,  #
                                           SERIAL_INFO_IS_OPEN: False,  #
                                           SERIAL_INFO_IS_READING: False  #
                                           }
                # 创建日志文件
                slp = value[1]
                if not os.path.exists(slp):
                    with open(slp, 'w', encoding='gbk') as f:
                        show_text = f"{ll} {nowtime('-')} {port} {value[0]} 串口日志文件已创建 {ll}"
                        prints(show_text, log_out_path=self.patch_log_path)
                        f.write('')

            # 检查端口配置
            if not self._check_serial_cfg():
                exit_force()
            print("开始串口2")

            prints(f"串口配置检查通过", log_out_path=self.patch_log_path)

            # 从self.serial_infos取出端口以及波特率
            ports = self.serial_infos.keys()
            baudrates = [self.serial_infos[port][SERIAL_INFO_BAUDRATE] for port in ports]

            # 去除COM0端口和0的波特率
            ports = [port for port in ports if port != 'COM0']
            print(f"开始串口6 { ports }")
            baudrates = [baudrate for baudrate in baudrates if baudrate != 0]
            print("开始串口4")

            # 批量打开串口
            prints(f"需要打开的串口:[{', '.join([port for port in ports])}]", log_out_path=self.patch_log_path)
            for port, baudrate in zip(ports, baudrates):
                prints(f"正在打开串口 [{port}]", log_out_path=self.patch_log_path)
                print(f"正在打开串口 [{port}]")
                print(f"正在打开串口22 [{port}]")
                t_create = threading.Thread(target=self._create_ser, args=(str(port), int(baudrate)))
                t_create.daemon = True  # 设置为守护线程，主程序退出时自动终止
                t_create.start()
                threads_created.append(t_create)
                time.sleep(period)  # 部分串口需要间隔时间打开
            print("开始串口3")

            prints(f"串口线程已创建 (共{len(threads_created)}条线程)", log_out_path=self.patch_log_path)

            tmp_tick = 0
            while tmp_tick < len(ports) * period * 2:
                tmp_tick += 1
                time.sleep(1)
                if all([self.serial_infos[port][SERIAL_INFO_IS_OPEN] for port in ports]):
                    break
            print("开始串口5")
            # 检查是否有失败的串口 (查询是否有串口对象为None)
            failed_ports = [port for port in ports if self.serial_infos[port][SERIAL_INFO_OBJ] is None]
            if len(failed_ports) > 0:
                prints(f"打开串口以下失败\n{failed_ports}", is_show_msg_box=None, log_out_path=self.patch_log_path)
                print(f"打开串口以下失败\n{failed_ports}")
                # 关闭串口
                for ser in open_serials:
                    ser.close()
                    prints(f"已关闭串口{ser.name}", log_out_path=self.patch_log_path)
                open_serials.clear()
                exit_force()
            prints(f"串口:[{', '.join([port for port in ports])}]打开成功", log_out_path=self.patch_log_path)
            print(f"串口:[{', '.join([port for port in ports])}]打开成功")
        except Exception as e:
            prints(f"打开串口失败: {e}", is_show_msg_box=True, log_out_path=self.patch_log_path)
            traceback.print_exc()
            exit_force()

    def close(self, *ports: str):
        """
        关闭串口

        :param ports: 串口号
        """

        if self.serial_infos is None or len(self.serial_infos) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return

        try:
            # 确保所有传入的端口都是字符串类型
            for port in ports:
                if port == 'COM0': continue
                if not isinstance(port, str):
                    prints(f"[{port}] 不是字符串类型\n关闭失败", is_show_msg_box=True, log_out_path=self.patch_log_path)
                    exit_force()

                self.serial_infos[port][SERIAL_INFO_OBJ].close()  # 关闭串口
                self.serial_infos[port][SERIAL_INFO_IS_OPEN] = False  # 标记为关闭
                self.serial_infos[port][SERIAL_INFO_IS_READING] = False  # 标记为关闭
                prints(f"已关闭串口 [{port}]", log_out_path=self.patch_log_path)
        except Exception as e:
            prints(f"关闭串口失败: {e}", is_show_msg_box=True, log_out_path=self.patch_log_path)
            exit_force()

    def close_alls(self):
        """
        关闭全部串口
        """
        if self.serial_infos is None or len(self.serial_infos) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return

        try:
            # 确保所有传入的端口都是字符串类型
            for port in self.serial_infos.keys():
                if port == 'COM0': continue
                self.serial_infos[port][SERIAL_INFO_IS_OPEN] = False  # 标记为关闭
                self.serial_infos[port][SERIAL_INFO_IS_READING] = False  # 标记为关闭
                time.sleep(1)
                self.serial_infos[port][SERIAL_INFO_OBJ].close()  # 关闭串口
                self.serial_infos[port][SERIAL_INFO_OBJ] = None
                prints(f"已关闭串口 [{port}]")
        except Exception as e:
            prints(f"关闭串口失败: {e}", is_show_msg_box=True, log_out_path=self.patch_log_path)
            exit_force()

    def write(self, port: str, command: List[int]):
        """
        向多串口写入多命令

        :param port: 串口
        :param command: 命令, [0x64, 0x65, 0x62, 0x75, 0x67, 0x5F, 0x66, 0x63, 0x20, 0x31]
        """
        # 'COM9':[boundrate1, log_path1, serial_obj1, True]

        if self.serial_infos is None or len(self.serial_infos) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return

        try:
            ser = self.serial_infos[port][SERIAL_INFO_OBJ]
            # 先写一个换行符
            ser.write(b'\n')
            # 写出指令
            ser.write(command)  # 转换为字节序列发送
            prints(f"[{port}] 写出指令 => {[hex(num).replace('0x', '').upper() for num in command]}", log_out_path=self.patch_log_path)

        except Exception as e:
            prints(f"写出指令失败: {e}", is_show_msg_box=False, log_out_path=self.patch_log_path)

    def read(self):
        """
        读取串口数据
        """

        if self.serial_infos is None or len(self.serial_infos) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return

        # 等待线程创建完成
        while len(self.serial_infos) != self.cur_cfg_size:
            time.sleep(1)

        # 'COM9':[boundrate1, log_path1, serial_obj1, True]
        threads_read = []  # 串口读取线程列表
        for port in self.serial_infos.keys():
            t_read = threading.Thread(target=self._read_serial_data, args=(port,))
            t_read.daemon = True  # 设置为守护线程，主程序退出时自动终止
            t_read.start()
            threads_read.append(t_read)
            time.sleep(1)

        tmp_ports = self.serial_infos.keys()

        tmp_tick = 0
        while tmp_tick < len(tmp_ports) * PERIOD * 2:
            tmp_tick += 1
            time.sleep(1)
            if all([self.serial_infos[port][SERIAL_INFO_IS_OPEN] for port in tmp_ports]):
                break

        # 检查所有的串口文件日志是否已经存在
        failed_serial_ports = []
        for port, ser_info in self.serial_infos.items():
            slp = ser_info[SERIAL_INFO_LOG_PATH]  # 路径
            if not os.path.exists(slp):
                failed_serial_ports.append(port)
        if len(failed_serial_ports) > 0:
            prints(f"串口:[{', '.join([port for port in failed_serial_ports])}]\n串口读取日志文件失败", is_show_msg_box=True, log_out_path=self.patch_log_path)
            exit_force()
        pass

    def get_all_ports(self):
        """
        获取所有串口

        :return: 串口列表 {串口: 波特率, ...}
        """

        if self.serial_infos is None or len(self.serial_infos) == 0:
            prints(f"当前没有配置串口或者串口未生效!", log_out_path=self.patch_log_path)
            return {}

        tmp_serial_infos = {}
        for port, value in self.serial_infos.items():
            tmp_serial_infos[port] = {SERIAL_INFO_BAUDRATE: value[SERIAL_INFO_BAUDRATE],  # 波特率
                                      SERIAL_INFO_IS_OPEN: value[SERIAL_INFO_IS_OPEN],  # 是否打开
                                      SERIAL_INFO_IS_READING: value[SERIAL_INFO_IS_READING]  # 是否正在读取
                                      }
        return tmp_serial_infos

    """ ----------------------------------------------- 内部方法 ----------------------------------------------- """

    def _create_patch_dir_file(self, patch_log_path):
        try:
            # 调试阶段如果 patch_log_path 为None, 则默认为当前文件夹下的 patch_log.txt
            if patch_log_path is None:
                patch_log_path = os.path.join(os.path.dirname(__file__), "report", f"patch_log_{nowtime()}.txt")
            # 创建脚本目录以及文件
            print(f"脚本日志目录 {patch_log_path}")
            if is_file_path(patch_log_path):
                patch_dir = os.path.dirname(patch_log_path)
                print(f"脚本日志目录11 {patch_dir}")
                if not os.path.exists(patch_dir):
                    os.makedirs(patch_dir)
                with open(patch_log_path, 'w', encoding='gbk') as f:
                    f.write(f"{ll} {nowtime('-')} 脚本流程日志 {ll}\n")
                return patch_log_path
            else:
                prints(f"请传入文件路径! {patch_log_path}", is_show_msg_box=True)
                exit_force()
        except Exception as e:
            prints(f"创建日志文件失败: {e}", is_show_msg_box=True)
            exit_force()

    def _read_serial_data(self, port):
        """
        读取串口数据

        :param port: 串口号
        """
        # 'COM9': {
        #     'baudrate': '921600', # 波特率
        #     'log_path': 'D:/report/serial_com9_2021-07-07-11-11-11.txt', # 串口日志路径
        #     'serial_obj': serial.Serial, # 串口对象
        #     'is_open': True, # 是否开启
        #     'is_reading':True # 是否正在读取
        # }

        ser_info = self.serial_infos[port]
        prints(f"正在读取串口 [{port}] 数据", log_out_path=self.patch_log_path)
        prints(f"日志文件路径: {ser_info[SERIAL_INFO_LOG_PATH]}", log_out_path=self.patch_log_path)
        tmp_bool = False

        if ser_info[SERIAL_INFO_IS_READING]:
            prints(f"串口 [{port}] 已经在读取中, 请勿重复读取", log_out_path=self.patch_log_path)
            return

        while True:
            # 如果串口已经打开并且没有在读取
            if ser_info[SERIAL_INFO_IS_OPEN]:
                data = ""
                try:
                    data = ser_info[SERIAL_INFO_OBJ].readline()
                except:
                    pass

                ser_info[SERIAL_INFO_IS_READING] = True  # 标记为正在读取

                if data and len(data) > 0 and data != b"":

                    if not tmp_bool:
                        prints(f"串口 [{port}] 产生日志回流,正常读取中...", log_out_path=self.patch_log_path)
                        tmp_bool = True

                    with open(ser_info[SERIAL_INFO_LOG_PATH], "a", encoding='gbk') as file:
                        try:
                            pre = f"[{nowtime('-')}] => "
                            out_content = pre + data.decode(encoding="gbk", errors='ignore')
                            out_content = out_content.strip('\n')
                            file.write(out_content)
                            file.flush()
                        except Exception as e:
                            prints(f"读取串口 [{port}] 数据失败: {e}", log_out_path=self.patch_log_path)

    def _create_ser(self, port, baudrate):
        """
        创建串口对象

        :param port:  串口号
        :param baudrate:  波特率
        """
        # 'COM9': {
        #     'baudrate': '921600', # 波特率
        #     'log_path': 'D:/report/serial_com9_2021-07-07-11-11-11.txt', # 串口日志路径
        #     'serial_obj': serial.Serial, # 串口对象
        #     'is_open': True, # 是否开启
        #     'is_reading':True # 是否正在读取
        # }
        try:
            # 创建串口对象 (先不要传递串口号, 否则会立马打开, 如果立马打开, 而此时如果有串口正在使用, 则会导致创建失败)
            system = platform.system()
            if system == "Windows":
                ser = serial.Serial(  #
                    port=port,  #
                    baudrate=baudrate,  # 波特率
                    parity=serial.PARITY_NONE,  # 校验位
                    bytesize=serial.EIGHTBITS,  # 数据位
                    stopbits=serial.STOPBITS_ONE  # 停止位
                )
            else:
                ser = serial.Serial(  #
                    baudrate=baudrate,  # 波特率
                    parity=serial.PARITY_NONE,  # 校验位
                    bytesize=serial.EIGHTBITS,  # 数据位
                    stopbits=serial.STOPBITS_ONE  # 停止位
                )
                ser.port = port  # 串口号, MAC需要等待ser创建成功后才去赋值串口号
            self.serial_infos[port] = {  #
                SERIAL_INFO_BAUDRATE: baudrate,  #
                SERIAL_INFO_LOG_PATH: self.serial_infos[port][SERIAL_INFO_LOG_PATH],  #
                SERIAL_INFO_OBJ: ser,  #
                SERIAL_INFO_IS_OPEN: True,  #
                SERIAL_INFO_IS_READING: False  #
            }
            prints('ser is none:',ser is None)
            prints('serial_infos:',self.serial_infos)

        except Exception as e:
            self.serial_infos[port] = {  #
                SERIAL_INFO_BAUDRATE: baudrate,  #
                SERIAL_INFO_LOG_PATH: self.serial_infos[port][SERIAL_INFO_LOG_PATH],  #
                SERIAL_INFO_OBJ: None,  #
                SERIAL_INFO_IS_OPEN: False,  #
                SERIAL_INFO_IS_READING: False  #
            }
            prints(f"打开串口{port}失败: {e}", log_out_path=self.patch_log_path)

    def _check_serial_write(self, port: str, command: List[int]):
        """
        检查串口写入参数的有效性

        :param port:  串口号
        :param command:  命令
        :return:  是否有效
        """
        # 检查 commands 参数的有效性
        if not command:
            prints("开发人员请输入写出指令!", is_show_msg_box=True)
            return False

        if not isinstance(port, str):
            prints(f"[{port}] 不是字符串类型", is_show_msg_box=True)
            return False
        if not port or port not in self.serial_infos.keys():
            prints(f"串口 <{port}] 未配置或is_use未生效!", is_show_msg_box=True)
            return False
        if not self.serial_infos[port][SERIAL_INFO_IS_OPEN]:
            prints(f"串口 <{port}] 未打开!", is_show_msg_box=True)
            return False

        if not command or len(command) == 0:
            prints(f"命令有空值,请检查!", is_show_msg_box=True)
            return False
        if not isinstance(command, list):
            prints(f"传入的命令不是列表类型!", is_show_msg_box=True)
            return False
        if not all(isinstance(i, int) for i in command):
            prints(f"传入的命令列表元素不是int类型!", is_show_msg_box=True)
            return False

        return True

    def _check_serial_cfg(self):
        """
        检查端口配置是否合法

        :return: 是否合法
        """
        # 'COM9':[boundrate1, log_path1, serial_obj1, True]

        # 非空判断
        if not self.serial_infos or len(self.serial_infos) == 0:
            prints(f"没有传入串口配置!", is_show_msg_box=True)
            return False

        # 判断serial_dict是否为字典类型
        if not isinstance(self.serial_infos, dict):
            prints(f"传入参数不是字典类型!", is_show_msg_box=True)
            return False
        # 检查路径是不是文件路径
        for key, value in self.serial_infos.items():
            if not is_file_path(value[SERIAL_INFO_LOG_PATH]):
                prints(f"传入的路径不是文件路径: {value[SERIAL_INFO_LOG_PATH]}", is_show_msg_box=True)
                return False
        # 查看key(端口)是否在电脑上存在
        ports = self.serial_infos.keys()  # 用户传入的端口
        detect_ports = [port.device for port in serial.tools.list_ports.comports()]  # 电脑上的端口
        not_detect_ports = [port for port in ports if port not in detect_ports]
        # 去除COM0端口
        not_detect_ports = [port for port in not_detect_ports if port != 'COM0']
        if not_detect_ports:
            prints(f"电脑端没有检测到: [{not_detect_ports}] 端口", is_show_msg_box=True)
            return False

        return True

# if __name__ == '__main__':
#
#     # 模拟创建串口文件
#     com4_path = os.path.join(os.path.dirname(__file__), "report", f"serial_com4_{nowtime()}.txt")
#     com5_path = os.path.join(os.path.dirname(__file__), "report", f"serial_com5_{nowtime()}.txt")
#     comx_paths = [com4_path, com5_path]
#     for comx_path in comx_paths:
#         patch_dir = os.path.dirname(comx_path)
#         if is_file_path(comx_path):
#             patch_dir = os.path.dirname(comx_path)
#         if not os.path.exists(patch_dir):
#             os.makedirs(patch_dir)
#         with open(comx_path, 'w', encoding='gbk') as f:
#             f.write('')
#
#     # 创建串口对象
#     sl = SerialLog()
#     prints(f"串口对象创建成功")
#     test_serial_dict = {'COM5': [921600, com4_path], 'COM4': [115200, com5_path]}
#     sl.open(test_serial_dict)
#     p_infos = sl.get_all_ports()
#     prints(f"获取全部串口: {p_infos}")
#     for i in range(5):
#         sl.write('COM4', [0x64, 0x65, 0x62, 0x75, 0x67, 0x5F, 0x66, 0x63, 0x20, 0x31])  # 对主控打开日志
#         time.sleep(1)
#     prints(f"COM4串口已发送指令")
#     sl.read()
#     sl.read()
#     prints(f"串口读取数据, 读取中...")
#     time.sleep(120)
#     sl.close_all()
#     prints(f"已关闭全部串口")
pass
