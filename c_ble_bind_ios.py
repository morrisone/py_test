from cProfile import label

import airtest.core.ios
import wda

from z_ui_ios import UiOS
from z_zimport import *
from z_ui import *
from z_log import *
from z_const import *

class BleBindIos:

    def __init__(self, dev_u2: wda.Client = None, plog: str = None):
        super().__init__()
        self.plog = plog  # 日志路径
        self.is_debug = True  # 是否是debug模式
        self.debug_pkg = 'com.hamedata.marstek'  # APP包名
        self.debug_serial = '00008030-000E5DD91E33802E'  # 手机序列号
        self.uv = UiOS(dev_u2=dev_u2, phone_serial=self.debug_serial)
        if self.uv is None: show_msgbox('设备对象初始化失败', "1-请传入设备对象\n2-或指定debug_serial并将is_debug设置为True")

        self.test_dev = 'MST_ACCP_2f3f'  # 需要测试的硬件名
        self.dev_title = 'MST_ACCP_2f3f'  # 输入的设备名称

    def step_start(self):
        if self.is_debug: self.step0_open_app()  # 打开APP
        self.step0_check_is_not_unbind()  # 检查设备之前是否已经解绑
        self.step1_click_dev_add()  # 点击添加设备
        self.step2_click_ble_add()  # 点击蓝牙添加
        self.step3_find_dev()  # 查找设备
        self.step4_input_dev_name()  # 输入设备名称
        self.step4_click_add_dev()  # 点击添加设备
        self.step5_skip()  # 跳过
        self.step6_click_dev()  # 点击设备(进入解绑)
        self.step7_swip_click_dev()  # 长按设备(解绑)

    def step0_open_app(self):
        return (  #
            self.uv.ui_close(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 关闭APP')  #
            .ui_sleep(2).ui_open(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 打开APP')  #
            .ui_print('\n')  #
        )

    def step0_check_is_not_unbind(self):
        return (  #
            self.uv.ui_print(f'[ step0 ]: 检查设备{self.dev_title}是否已解绑')  #

            # 解除升级弹窗
            .ui_exist('发现一个新固件',  #
                      if_exist=lambda _: (  #
                          self.uv.ui_print('[ step0 ]: 弹出了[新固件升级]弹窗')  #
                          .ui_print('[ step0 ]: 勾选[不再提示]选项')  #
                          .ui_click(xp_checkbox_in_dev_detail_update_dialog)  #
                          .ui_print('[ step0 ]: 点击[确定]按钮')  #
                          .ui_click('取消')),  #
                      if_not_exist=lambda _: self.uv.ui_go_on()  #
                      )  #

            # 进入解绑步骤
            .ui_exist(  #
                self.dev_title,  #
                if_exist=lambda _: (  # 如果当前是出于设备未解绑的界面, 则执行解绑步骤
                    self.uv.ui_print('[ step0 ]: 设备上次未解绑, 开始进入解绑步骤'),  #
                    self.step6_click_dev(),  # 点击标题
                    self.step7_swip_click_dev(),  # 长按设备解绑
                    self.uv.ui_print('\n')  #
                ),  #

                if_not_exist=lambda _: (  #
                    self.uv.ui_go_on()  # 如果当前是出于设备已解绑的界面, 则继续执行
                ))  #
        )

    def step1_click_dev_add(self):
        return (  #
            self.uv.ui_sleep(2)  #
            .ui_exist('您还没有添加设备，赶紧添加一个试试吧！', is_raise=True, raise_text='不在当前页面')  #
            .ui_print('[ step1 ]: 开始[添加设备]按钮')  #
            .ui_keyboard_hide()
            .ui_sleep(2)
            .ui_click('添加设备')  #
            .ui_print('[ step1 ]: 点击了[添加设备]按钮')  #
            .ui_print('\n')  #
        )

    def step2_click_ble_add(self):
        return (  #
            self.uv.ui_sleep(2)  #
            .ui_print('[ step2 ]: : 找到了[蓝牙添加]按钮')  #
            .ui_click('蓝牙添加')  #
            .ui_print('[ step2 ]: : 点击了[蓝牙添加]按钮')  #
            .ui_print('\n')  #
        )

    def step3_find_dev(self):
        return (self.uv.ui_sleep(6)  #
                .ui_print(f'[ step3 ]: 开始查找指定设备[{self.test_dev}]')  #
                .ui_exist(f'{self.test_dev}',  #
                          if_exist=lambda _: self._step3_if_dev(),  #
                          if_not_exist=lambda _: self._step3_if_not_dev()  #
                          )  #
                )

    def _step3_if_dev(self):
        return self._step3_click_dev()  # 点击设备

    def _step3_if_not_dev(self, count=0, refresh=0):
        return (  # 如果没找到就滑动
            self.uv.ui_go_on()  #
            .ui_print(f"[ step3 ]: 没有找到[{self.test_dev}]")  #
            .ui_swipe(0.5, 0.7, 0.5, 0.3)  #
            .ui_print(f'[ step3 ]: 准备进行第{count + 1}次滑动, 当前已经刷新{refresh}次')  #
            .ui_exist(f'{self.test_dev}',  #

                      if_exist=lambda _: (  # 如果找到了
                          self._step3_click_dev(),  # 点击设备
                      ),

                      if_not_exist=lambda _: (  #
                          self._step3_if_not_dev(count + 1, refresh) if count < 3 and refresh <= 1  # 没有刷新过 且 没有超过滑动3次
                          else self._step3_click_refresh(refresh + 1)  # 如果滑动了3次还没找到, 则刷新1次

                      )  #
                      )  #

        )  #

    def _step3_click_refresh(self, refresh):
        return (  #
            (  # 刷新一次后还是没找到
                self.uv.ui_print(f'[ step3 ]: 始终未能找到指定的[{self.test_dev}]设备')  #
                .ui_print('\n')  #
                .ui_raise(f'{CASE_BLE_TIP1}:[{self.test_dev}]')  #
            ) if refresh > 1  #

            else (  # 刷新一次, 然后再次递归查找
                self.uv.ui_print(f'[ step3 ]: 没找到[{self.test_dev}], 点击重新获取周边设备')  #
                .ui_print('\n')  #
                .ui_click('点击重新获取周边设备')  #
                .ui_sleep(5),  #
                self._step3_if_not_dev(0, refresh)  # 递归再次找3次
            )  #
        )

    def _step3_click_dev(self):
        return (  #
            self.uv.ui_print(f"[ step3 ]: 找到了[{self.test_dev}]")  #
            .ui_sleep(1)  #
            .ui_click(f'{self.test_dev}')  #
            .ui_print(f'[ step3 ]: 点击了[{self.test_dev}]')  #
            .ui_print('\n')  #
        )

    def step4_input_dev_name(self, count=0):
        return (  #
            self.uv.ui_sleep(5)  #
            .ui_exist('蓝牙添加设备中',  #
                      if_exist=lambda _: (self.step4_input_dev_name(count + 1) if count < 4 else self.uv.ui_raise(f'{CASE_BLE_TIP2}')),  #
                      if_not_exist=lambda _: (  #
                          self.uv.ui_go_on()  #
                          .ui_exist('点击重新获取周边设备',  #
                                    if_exist=lambda _: (self.uv.ui_raise(f'{CASE_BLE_TIP3}')),  #
                                    if_not_exist=lambda _: self.uv.ui_go_on()  #
                                    )  #
                      )  #
                      )  #
            .ui_print('[ step4 ]: 开始查找[正在输入设备名称]')  #
            .ui_exist('请输入设备的名称')  #
            .ui_input('请输入设备的名称', f'{self.dev_title}')  #
            .ui_print('[ step4 ]: 找到了[正在输入设备名称]')  #
            .ui_print('\n')  #
        )

    def step4_click_add_dev(self):
        return (  #
            self.uv.ui_sleep(2)  #
            .ui_print('[ step4 ]: 开始查找[添加设备]按钮')  #
            .ui_click('添加设备')  #
            .ui_print('[ step4 ]: 点击了[添加设备]按钮')  #
            .ui_print('\n')  #
        )

    def step5_skip(self):
        return (  #
            self.uv.ui_sleep(5)  #
            .ui_print('[ step5 ]: 开始查找[跳过]按钮')  #
            .ui_click('跳过')  #
            .ui_print('[ step5 ]: 点击了[跳过]按钮')  #
            .ui_sleep(2)  #
            .ui_exist('设置微型逆变器',  # 如果出现了[设置微型逆变器]的页面, 则点击返回
                      if_exist=lambda _: (  #
                          self.uv.ui_print('[ step5 ]: 跳转到[设置微型逆变器]页面')  #
                          .ui_print('[ step5 ]: 开始点击[返回]按钮')  #
                          .ui_back()  #
                          .ui_print('[ step5 ]: 点击了[返回]按钮')  #
                      ),  #

                      if_not_exist=lambda _: self.uv.ui_go_on()  # 如果没有出现[设置微型逆变器]的页面, 则继续执行
                      )  #
            .ui_exist('发现一个新固件',  #
                      if_exist=lambda _: (  #
                          self.uv.ui_print('[ step5 ]: 弹出了[新固件升级]弹窗')  #
                          .ui_print('[ step5 ]: 勾选[不再提示]选项')  #
                          .ui_click(xp_checkbox_in_dev_detail_update_dialog)  #
                          .ui_print('[ step5 ]: 点击[确定]按钮')  #
                          .ui_click('取消')),  #
                      if_not_exist=lambda _: self.uv.ui_go_on()  #
                      )  #
            .ui_print('\n')  #
        )

    def step6_click_dev(self):
        return (  #
            self.uv.ui_sleep(5)  #
            .ui_print(f'[ step6 ]: 开始查找[{self.dev_title}]标题')  #
            .ui_click(f'{self.dev_title}')  #
            # .ui_click(xp_dev_title)  #
            .ui_print(f'[ step6 ]: 点击了[{self.dev_title}]标题')  #
            .ui_print('\n')  #
        )

    # def step7_long_click_dev(self):
    #     return (  #
    #         self.uv.ui_sleep(2)  #
    #         .ui_print(f'[ step7 ]: 开始长按[{self.dev_title}]')  #
    #         .ui_long_click(f'{self.dev_title}')  #
    #         .ui_print(f'[ step7 ]: 长按了[{self.dev_title}]')  #
    #         .ui_print('\n')  #
    #
    #         .ui_sleep(1)  #
    #         .ui_print('[ step7 ]: 开始点击[删除]按钮')  #
    #         .ui_click('删除')  #
    #         .ui_print('[ step7 ]: 点击了[删除]按钮')  #
    #         .ui_print('\n')  #
    #
    #         .ui_sleep(1)  #
    #         .ui_print('[ step7 ]: 开始点击[确定]按钮')  #
    #         .ui_click('确定')  #
    #         .ui_print('[ step7 ]: 点击了[确定]按钮').ui_print('\n')  #
    #
    #         .ui_sleep(5)  #
    #         .ui_exist("设备管理", is_raise=True, raise_text="未跳转到[设备管理]界面")  #
    #         .ui_print('[ step7 ]: 跳转到[设备管理]界面')  #
    #         .ui_print('[ step7 ]: 开始点击[返回 < ]按钮')  #
    #         .ui_click(btn_back_dev_manager)  #
    #         .ui_print('[ step7 ]: 点击了[返回 < ]按钮')  #
    #         .ui_print('\n')  #
    #
    #         .ui_sleep(5)  #
    #         .ui_exist("暂无设备", is_raise=True, raise_text="未跳转到[设备管理]界面")  #
    #         .ui_print('[ step7 ]: 跳转回了[添加设备]界面')  #
    #         .ui_print('[ step7 ]: 解绑成功')  #
    #         .ui_print('\n')  #
    #     )

    def step7_swip_click_dev(self):
        return (  #
            self.uv.ui_sleep(2)  #
            .ui_print(f'[ step7 ]: 开始左滑[{self.dev_title}]')  #
            .ui_swipe_exe_x(self.dev_title)  #
            .ui_print(f'[ step7 ]: 左滑了[{self.dev_title}]')  #
            .ui_print('\n')  #

            .ui_sleep(2)  #
            .ui_print('[ step7 ]: 开始点击[删除]按钮')  #
            .ui_click('删除')  #
            .ui_print('[ step7 ]: 点击了[删除]按钮')  #
            .ui_print('\n')  #

            .ui_sleep(1)  #
            .ui_print('[ step7 ]: 开始点击[确定]按钮')  #
            .ui_click('确定')  #
            .ui_print('[ step7 ]: 点击了[确定]按钮').ui_print('\n')  #

            .ui_sleep(5)  #
            .ui_exist("设备管理", is_raise=True, raise_text="未跳转到[设备管理]界面")  #
            .ui_print('[ step7 ]: 跳转到[设备管理]界面')  #
            .ui_print('[ step7 ]: 开始点击[返回 < ]按钮')  #
            .ui_click(btn_back_dev_manager_ios)  #
            .ui_print('[ step7 ]: 点击了[返回 < ]按钮')  #
            .ui_print('\n')  #

            .ui_sleep(5)  #
            .ui_exist("暂无设备", is_raise=True, raise_text="未跳转到[设备管理]界面")  #
            .ui_print('[ step7 ]: 跳转回了[添加设备]界面')  #
            .ui_print('[ step7 ]: 解绑成功')  #
            .ui_print('\n')  #
        )

if __name__ == '__main__':
    try:
        for i in range(2):
            print(i)
        dev = wda.Client('http://127.0.0.1:8100')
        # ele = dev(xpath=btn_back_dev_manager_ios)
        # ele = dev(label="添加设备")
        dev.send_keys('\n')
        # x, y, w, h = ele.bounds
        # Rect(x=, y=, width=, height=)
        # width, height = dev.window_size()
        # if ele.exists:
        #     print("存在")
        #     print(f"{x + 10 }")
        #     print(f"{y + 10}")
        #     print(f"{x},{y},{w},{h}")
        #     print(f"{x + 10}, {y + 10}")
        #     # dev.click(x + 10 , y + 10 )
        #     # #     # ele.get(timeout=3)
        #     # #     # sleep(2)
        #     # #     ele.clear_text()
        #     # #     ele.set_text("MST_ACCP_2f3f")
        # else:
        #     print("不存在")
        # sleep(2)
        # ele1 = dev(value="MST_ACCP_2f3f")
        # if ele1.exists:
        #     print("存在")
        # else:
        #     print("不存在")
        # if ele.exists:
        #     print(f"{x}")
        #     print(f"{y}")
        #     print(f"{w}")
        #     print(f"{h}")
        #     dev.swipe(x + 20, y, x - 20, y)
        # else:
        #     print(f"未发现元素")
        BleBindIos().step_start()
    except Exception as e:
        print('捕获到的异常是: ', e)
pass
