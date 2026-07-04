from z_zimport import *
from z_log import *
import tkinter as tk
from tkinter import messagebox, Toplevel

from z_log import *

class LogWindow:
    def __init__(self, title="", root=None):
        # 主窗体统一由外部传入, 旨在避免内部创建多个主窗体导致窗体覆盖
        self.root = Toplevel(root)
        self.root.geometry("1200x750")
        self.root.title(f"{title} 日志")
        self.root.configure(bg="black")
        self.export_button = None
        self.refresh_button = None
        self.closed = False
        self.auto_scroll = True
        self.is_refreshing = True

        # 创建文本区域，禁用内置滚动条
        self.text_widget = tk.Text(self.root, wrap=tk.WORD, font=("黑体", 11), bg="black", fg="white", padx=25, pady=0)
        self.text_widget.grid(row=0, column=0, sticky="nsew")

        # 使窗口能够调整大小时适应文本框
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # 创建底部的按钮栏
        self.create_button_bar()

        # 处理窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # 绑定鼠标滚轮滚动事件
        self.text_widget.bind("<MouseWheel>", self.on_scroll())

    def create_button_bar(self):
        """创建位于底部的按钮栏，带有横向滚动功能"""
        button_bar_frame = tk.Frame(self.root, bg="#2b2b2b", height=60)
        button_bar_frame.grid(row=1, column=0, sticky="ew")
        button_bar_frame.grid_propagate(False)

        canvas = tk.Canvas(button_bar_frame, bg="#2b2b2b", highlightthickness=0, bd=0, height=60)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=0, pady=0)

        scrollbar = tk.Scrollbar(button_bar_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        canvas.configure(xscrollcommand=scrollbar.set)

        button_frame = tk.Frame(canvas, bg="#2b2b2b")
        button_window = canvas.create_window((0, 0), window=button_frame, anchor="nw")

        button_frame.grid_rowconfigure(0, weight=1)
        button_frame.grid_rowconfigure(2, weight=1)
        button_frame.grid_columnconfigure(0, weight=1)

        def resize_button_frame(event):
            canvas_height = event.height
            canvas.itemconfig(button_window, height=canvas_height)
            canvas.config(scrollregion=canvas.bbox("all"))

        canvas.bind("<Configure>", resize_button_frame)

        def update_button_frame_width():
            button_frame.update_idletasks()
            canvas.config(scrollregion=canvas.bbox("all"))

        button_frame.bind("<Configure>", update_button_frame_width())

        # 刷新按钮
        self.refresh_button = tk.Button(button_frame, text="刷新中", width=10, height=1, command=self.toggle_refresh, bg="#212121", fg="blue", justify="center", padx=8, pady=5)
        self.refresh_button.grid(row=1, column=0, padx=(10, 16), pady=0, sticky="nsew")

        # 复制按钮
        self.export_button = tk.Button(button_frame, text="复制", width=10, height=1, command=self.copy_to_clipboard, bg="#212121", fg="blue", justify="center", padx=8, pady=5)
        self.export_button.grid(row=1, column=1, padx=(0, 10), pady=0, sticky="nsew")

        button_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

        scrollbar.pack_forget()

    def toggle_refresh(self):
        """切换刷新状态"""
        self.is_refreshing = not self.is_refreshing
        if self.is_refreshing:
            self.refresh_button.config(text="刷新中", bg="#212121", fg="white")
            self.text_widget.yview_moveto(0)
        else:
            self.refresh_button.config(text="停止中", bg="#e0e0e0", fg="black")
            show_msgbox("暂停中", "日志显示已暂停")

    def copy_to_clipboard(self):
        """将文本内容复制到剪贴板"""
        try:
            self.root.clipboard_clear()  # 清空剪贴板
            text = self.text_widget.get(1.0, tk.END).strip()  # 获取文本内容
            self.root.clipboard_append(text)  # 将文本内容复制到剪贴板
            show_msgbox("复制成功", "日志内容已复制到剪贴板")  # 提示用户复制成功
        except Exception as e:
            show_msgbox("复制失败", f"复制内容失败: {str(e)}")  # 提示用户复制失败

    def on_close(self):
        self.closed = True
        self.root.withdraw()
    def on_scroll(self):
        """仅允许鼠标滚轮滚动"""
        self.auto_scroll = False

    def add_log(self, log_text, mode=LogMode.OVERRIDE, is_last_msgbox=False, window_title=""):
        """
        显示日志

        :param log_text: 日志文本
        :param mode:  模式
        :param is_last_msgbox: 是否显示最后的弹窗
        :param window_title: 标题
        :return:
        """
        # 改变窗口标题
        self.root.title(f"{window_title}日志")
        # 根据模式决定是追加还是覆盖日志，默认覆盖模式
        if not self.is_refreshing:
            return

        if self.closed:
            self.closed = False
            self.root.deiconify()

        if mode == LogMode.APPEND:
            self.text_widget.insert(tk.END, log_text + "\n")
        elif mode == LogMode.OVERRIDE:
            self.text_widget.delete(1.0, tk.END)
            self.text_widget.insert(tk.END, log_text + "\n")

        self.text_widget.yview_moveto(0)

        # 是否弹窗提示
        if is_last_msgbox:
            self.root.destroy()
            exit_force()
            # resp = show_msgbox(f"测试完成", f"[{window_title}]\n用例测试全部完成")
            # if resp == 1 or resp == 'ok':
            #     self.root.destroy()
            #     exit_force()

# class My:
#     def __init__(self):
#         self.logwindow = None
#         self.thread = None
#
#     def start(self):
#         if self.logwindow is None:
#             self.logwindow = LogWindow()
#             # 在子线程中运行while循环，不阻塞主线程
#             self.thread = threading.Thread(target=self.run_business_logic, daemon=True)
#             self.thread.start()
#
#         self.logwindow.start()  # 启动Tkinter主循环
#
#     def run_business_logic(self):
#         for _ in range(120):  # 限定循环次数
#             mylog = self.out_report()
#             self.logwindow.add_log(mylog, mode=LogMode.OVERRIDE)  # 覆盖模式
#             time.sleep(1)  # 模拟日志生成的延迟
#
#     def out_report(self):
#         # 模拟日志产生
#         log = f"业务日志: {time.strftime('%Y-%m-%d %H:%M:%S')}"
#         log += """v1 = safe_get(lambda: "\n")
#             v2 = safe_get(lambda: f"{vv} <report> [{self.phone_serial}] 脚本执行报告 {vv}")
#             v3 = safe_get(lambda: f"版本信息 ==> APP包名={self.cfg_dict[KEY_APP_PKG]}, APP版本={self.cfg_dict[KEY_APP_VER]}, 设备大包版本={self.cfg_dict[KEY_DEV_BIG_VER]}, 设备小包版本={self.cfg_dict[KEY_DEV_SMALL_VER]}")
#             v4 = safe_get(lambda: f"手机信息 ==> {adbusb.get_phone_info(self.phone_serial)}")
#             v5 = safe_get(lambda: f"设备信息 ==> 名称={self.cfg_dict[KEY_DEV_NAME]}, 波特率={self.cfg_dict[KEY_DEV_BAUDRATE]}")
#             v6 = safe_get(lambda: f"开始时间 ==> {turnTime(self.start_time)}")
#             v7 = safe_get(lambda: f"结束时间 ==> {turnTime(self.end_time)}")
#             v8 = safe_get(lambda: f"总用时 ==> {turnHMS(self.duration)}")
#             v9 = safe_get(lambda: f"业务设定总次数 ==> {self.total_count}")
#             v10 = safe_get(lambda: f"业务实际执行次数 ==> {self.increase_count - 1}")
#             v11 = safe_get(lambda: f"业务成功次数 ==> {self.success_count}")
#             v12 = safe_get(lambda: f"业务成功率 ==> {self.success_count / (self.increase_count - 1 if self.increase_count > 1 else 1) * 100:.2f}%")
#             v13 = safe_get(lambda: f"业务失败时间点 ==> {self.failed_times}")
#             v14 = safe_get(lambda: f"蓝牙出现不可用的时间点 ==> {self.ble_disable_times if len(self.ble_disable_times) > 0 else '无记录'}")
#             v15 = safe_get(lambda: f"蓝牙出现断连/关闭的时间点 ==> {self.ble_off_state_times if len(self.ble_off_state_times) else '无记录'}")
#             v16 = safe_get(lambda: f"蓝牙出现的地址 ==> {self.ble_addresss if len(self.ble_addresss) else '无记录'}")
#             v17 = safe_get(lambda: f"蓝牙已开启时长(小时) ==> {self.ble_time_since_enabled if not self.ble_time_since_enabled is '' else '无记录'}")
#             v18 = safe_get(lambda: f"WIFI出现的名称 ==> {self.wifi_ssids if len(self.wifi_ssids) else '无记录'}")
#             v19 = safe_get(lambda: f"WIFI出现的BSSID ==> {self.wifi_bssids if len(self.wifi_bssids) else '无记录'}")
#             v20 = safe_get(lambda: f"WIFI出现的MAC ==> {self.wifi_macs if len(self.wifi_macs) else '无记录'}")
#             v21 = safe_get(lambda: f"WIFI未连接到网络的时间点 ==> {self.wifi_supplicant_states_no_complet if len(self.wifi_supplicant_states_no_complet) else '无记录'}")
#             v22 = safe_get(lambda: f"WIFI出现RSSI较差强度(低于-55dbm)的时间点 ==> {self.wifi_worse_rssis if len(self.wifi_worse_rssis) else '无记录'}")
#             v23 = safe_get(lambda: f"WIFI出现连接速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_link_speeds if len(self.wifi_worse_link_speeds) else '无记录'}")
#             v24 = safe_get(lambda: f"WIFI出现TX速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_tx_speeds if len(self.wifi_worse_tx_speeds) else '无记录'}")
#             v25 = safe_get(lambda: f"WIFI出现RX速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_rx_speeds if len(self.wifi_worse_rx_speeds) else '无记录'}")
#             v26 = safe_get(lambda: f"WIFI出现环境评估分数较差(低于55分)的时间点 ==> {self.wifi_worse_scores if len(self.wifi_worse_scores) else '无记录'}")
#             v27 = safe_get(lambda: f"WIFI出现重试发送的时间点 ==> {self.wifi_retry_tx_pks if len(self.wifi_retry_tx_pks) else '无记录'}")
#             v28 = safe_get(lambda: f"WIFI出现丢包发送的时间点 ==> {self.wifi_lost_tx_pks if len(self.wifi_lost_tx_pks) else '无记录'}")
#             v29 = safe_get(lambda: f"脚本执行完整率 ==> {(self.increase_count - 1) / self.total_count * 100:.2f}%")
#             v30 = safe_get(lambda: f"录屏/设备异常次数 ==> {self.prepare_error_count}")
#             v31 = safe_get(lambda: f"脚本执行异常次数 ==> {self.patch_error_count}")
#             v32 = safe_get(lambda: f"脚本错误集合 ==> {self.prepare_or_patch_errors}")"""
#         return log
#
# # 主程序
# if __name__ == "__main__":
#     my_business = My()
#     my_business.start()
pass
