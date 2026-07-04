import subprocess
import os
import time
import console_ctrl
from z_adb import adbusb
from z_log import *

class Recorder:

    def __init__(self, phone_serial, output_dir):
        """
        初始化

        :param phone_serial: 手机序列号
        :param output_dir: 录屏文件输出目录
        """
        self.scrcpy_path = os.path.join(os.getcwd(), "scrcpy", "scrcpy.exe")
        self.phone_serial = phone_serial
        self.output_dir = output_dir
        self.output_file = None
        self.scrcpy_processes = {}  # 保存每个设备对应的 scrcpy 进程
        if not os.path.exists(output_dir): os.makedirs(self.output_dir, exist_ok=True)

    def start_recording(self):
        """
        开始录制
        """
        # 检查手机是否连接
        if not adbusb.has_devices():
            prints(f"当前 <{self.phone_serial}> 手机没有连接!", is_show_msg_box=True)
            return

        # 录屏文件名
        self.output_file = os.path.join(self.output_dir, f"录制_{self.phone_serial}_{nowtime()}.mp4")
        command = [self.scrcpy_path,  # scrcpy.exe 路径
                   "--no-window",  # 不显示窗口
                   "--no-display",  # 不显示设备屏幕
                   "-s", self.phone_serial,  # 指定设备序列号
                   "--record", self.output_file  # 启用录制
                   ]

        # 启动录制
        scrcpy_process = subprocess.Popen(command, shell=True, creationflags=subprocess.CREATE_NEW_CONSOLE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.scrcpy_processes[self.phone_serial] = scrcpy_process
        prints(f"设备 <{self.phone_serial}> 开始录制，视频将保存到: {self.output_file}")

    def stop_recording(self):
        """
        停止录制
        """
        # 如果已经全部停止, 则不再遍历
        if all([not process or process.poll() is not None for process in self.scrcpy_processes.values()]):
            prints(f"设备<{self.phone_serial}>的录制已停止")
            return

        for serial, process in self.scrcpy_processes.items():
            if process and process.poll() is None:  # 检查进程是否在运行
                try:
                    console_ctrl.send_ctrl_c(process.pid)  # 使用 Ctrl+C 停止进程
                    prints(f"设备 <{serial}> 的录制已停止。")
                except subprocess.TimeoutExpired:
                    prints(f"设备 <{serial}> 的录制优雅终止失败，尝试强制终止。")
                    process.terminate()
                    process.wait()
                    prints(f"设备 <{serial}> 的录制已强制停止。")
                finally:
                    self.scrcpy_processes[serial] = None

    def remove_record(self):
        """
        删除录制文件
        """
        # 删除录屏文件
        if self.output_file and os.path.exists(self.output_file):
            os.remove(self.output_file)
            prints(f"设备 <{self.phone_serial}> 的录制文件已删除。")

    def error_recording(self, modify_name = "脚本异常"):
        """
        异常时的处理(外部主动触发)
        """
        self.stop_recording()
        prints(f"异常, 设备 <{self.phone_serial}> 的录制已停止, 正在等待录制文件生成(3s)...")
        time.sleep(3) # 等待录屏文件生成
        # 修改名字前缀为脚本异常
        if self.output_file and os.path.exists(self.output_file):
            new_output_file = self.output_file.replace("录制", modify_name)
            os.rename(self.output_file, new_output_file)
            prints(f"设备 <{self.phone_serial}> 的录制文件已重命名为: {new_output_file}")

# if __name__ == "__main__":
#     recorder = Recorder()
#     recorder.start_recording()
#     time.sleep(5)
#     recorder.stop_recording()
