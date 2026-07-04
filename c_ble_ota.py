import PIL
import wda
from PIL import Image, ImageGrab
from z_ui_ios import UiOS
# from z_zimport import *
from z_ui import *
from z_log import *
from z_const import *

class BleOta:

    def __init__(self, ocallback: callable, dev_u2: Device = None, plog: str = None):
        super().__init__()
        self.is_debug = True  # 是否是debug模式
        self.debug_pkg = 'com.hamedata.marstek'  # APP包名
        self.debug_serial = '00008030-000E5DD91E33802E'  # 手机序列号
        self.uv = UiOS(dev_u2=dev_u2, phone_serial=self.debug_serial)
        if self.uv is None: show_msgbox('设备对象初始化失败', "1-请传入设备对象\n2-或指定debug_serial并将is_debug设置为True")

        self.ocallback = ocallback  # 回调函数
        self.OMAX_COUNT = 100  # 正常流程最大用例执行次数
        self.OMAX_CASE_EXP_COUNT = 20  # 最大用例异常重试次数
        self.ORETRY_COUNT = 3  # 最大点击升级重试次数
        self.OMAX_UPDATE_CHECK = 100  # 最大升级检查次数
        self.OPREIOD_CHECK_DURATION = 5  # 每一轮升级的进度检查间隔时间
        self.OWAIT_SUCCESS_RESET_TIME = 5  # 当升级成功后, 等待机器重启的时间
        self.OWAIT_FAILED_RESET_TIME = 180  # 当升级失败后, 等待机器重启的时间

        self.otest_count = 0  # 当前用例执行次数
        self.oexp_count = 0  # 当前异常重启次数
        self.onot_find_element_count = [0]  # 未找到元素次数
        self.ono_find_setting_btn_count = [0]  # 未找到设置按钮次数
        self.ono_ble_conn_count = [0]  # 未连接蓝牙次数
        self.ono_popup_count = [0]  # 未弹出提示框次数(未弹出正常或者失败提示框)
        self.ono_no_failed_or_no_success_count = [0]  # 未弹出失败或者成功提示框次数
        self.oovertime_count = [0]  # 超时次数
        self.oretry_count = [0]  # 重试次数
        self.oota_failed_count = [0]  # OTA升级失败次数
        self.oota_success_count = [0]  # OTA升级成功次数

        self.VERSION1 = '113'
        self.VERSION2 = '115'
        self.cur_version = self.VERSION1
        self.target_version = self.VERSION2

    def _ocal_rate(self):
        f_s_t_count = self.oota_failed_count[0] + self.oota_success_count[0]
        divr = 0 if f_s_t_count == 0 else self.oota_success_count[0] / f_s_t_count
        oresult = round(divr, 2)
        return str(oresult * 100) + '%'

    def _add_otest_count(self):
        self.otest_count += 1

    def _oreport(self):
        (  #
            self.uv  #
            .ui_print(f'{ll}')  #
            .ui_print(f'OTA升级成功率: {self._ocal_rate()}')  #
            .ui_print(f'OTA升级失败次数: {self.oota_failed_count[0]}次')  #
            .ui_print(f'OTA升级成功次数: {self.oota_success_count[0]}次')  #
            .ui_print(f'OTA升级超时次数: {self.oovertime_count[0]}次')  #
            .ui_print(f'用例执行总次数: {self.otest_count}次')  #
            .ui_print(f'脚本异常次数: {self.onot_find_element_count[0]}次')  #
            .ui_print(f'异常重启次数: {self.oexp_count}次')  #
            .ui_print(f'未找到设置按钮次数: {self.ono_find_setting_btn_count[0]}次')  #
            .ui_print(f'未连接蓝牙次数: {self.ono_ble_conn_count[0]}次')  #
            .ui_print(f'未弹出提示框次数: {self.ono_popup_count[0]}次')  #
            .ui_print(f'未显示失败或者成功提示框(APP页面异常BUG)次数: {self.ono_no_failed_or_no_success_count[0]}次')  #
            .ui_print(f'重试次数: {self.oretry_count[0]}次')  #
            .ui_print(f'{ll}')  #
            ,  #
            self.ocallback(f"""
                OTA升级成功率: {self._ocal_rate()}\n
                OTA升级失败次数: {self.oota_failed_count[0]}次\n
                OTA升级成功次数: {self.oota_success_count[0]}次\n
                OTA升级超时次数: {self.oovertime_count[0]}次\n
                用例执行总次数: {self.otest_count}次\n
                脚本异常次数: {self.onot_find_element_count[0]}次\n
                异常重启次数: {self.oexp_count}次\n
                未找到设置按钮次数: {self.ono_find_setting_btn_count[0]}次\n
                未连接蓝牙次数: {self.ono_ble_conn_count[0]}次\n
                未弹出提示框次数: {self.ono_popup_count[0]}次\n
                未显示失败或者成功提示框(APP页面异常BUG)次数: {self.ono_no_failed_or_no_success_count[0]}次\n
                重试次数: {self.oretry_count[0]}次\n
                """))

    def step_start(self, ocount=0):
        if ocount >= 10:
            (  #
                self.uv  #
                .ui_print('[ step0 ]: 超过50次异常重启APP, 用例已无法再进行, 强制退出')  #
                .ui_print('[ step0 ]: 已测得当前数据如下: ')  #
                .ui_dofun(self._oreport)  #
            )
            show_msgbox('重试次数超限', '超过50次重启APP, 用例已无法再进行, 强制退出')
            exit_force()
        else:
            # 记录异常重启次数
            if ocount > self.oexp_count: self.oexp_count = ocount
            # 进入用例
            while self.otest_count < self.OMAX_COUNT:

                (  #
                    self.uv  #
                    .ui_print(f'{bb}')  #
                    .ui_print(f'[ step0 ]: 当前顺利执行用例的次数: 第{self.otest_count}次, 脚本异常重试: [{self.oexp_count}]次')  #
                    .ui_print(f'[ step0 ]: 当前已测得数据: ')  #
                    .ui_dofun(self._oreport())  #
                )

                try:
                    if self.is_debug: self.step0_open_app()  # 打开APP
                    self.step1_page_device_detail(ocount)  # 进入设备详情页
                    self.otest_count += 1  # 执行完毕自增+1
                except Exception as oe:
                    (self.uv  #
                     .ui_print(f'[ step0 ]: 用例执行异常, 异常信息: {oe}')  #
                     .ui_dofun(lambda: self.onot_find_element_count.__setitem__(0, self.onot_find_element_count[0] + 1))  #
                     .ui_dofun(self.step_start, ocount + 1)  #
                     )

            # 用例测试完成
            (  #
                self.uv.ui_print(f'[ step0 ]: 用例测试完成, 数据如下:')  #
                .ui_dofun(self._oreport)  #
            )

    def step0_open_app(self):
        return (  #
            self.uv.ui_close(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 关闭APP')  #
            .ui_sleep(2)  #
            .ui_open(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 打开APP')  #
            .ui_print('\n')  #
        )

    def step1_page_device_detail(self, count1):
        (  # 判断[设置按钮]是否存在
            self.uv  #
            .ui_sleep(5)  #
            .ui_print('[ step1 ]: 检查上次是否有失败的升级弹窗')  #
            .ui_exist(xp_dev_last_update_fail_pop,  #

                      if_exist=lambda _: (  #
                          self.uv  #
                          .ui_print("[ step1 ]: 点击确定")  #
                          .ui_click("确定")  #
                          .ui_print("[ step1 ]: 进入到设置页")  #
                          .ui_dofun(self.step2_page_setting_list, count1)  #
                      ),  #
                      if_not_exist=lambda _: (self.uv.ui_go_on())  #
                      )  #

            .ui_print('[ step1 ]: 点击设置按钮')  #
            .ui_click(get_setting_icon(self.uv.phone_serial)[CV_BOUNDS])  #
            .ui_print('[ step1 ]: 检查是否进入了设置页')  #
            .ui_exist('设备 : ',  #
                      if_exist=lambda _: (  #
                          self.uv  #
                          .ui_print('[ step1 ]: 进入到了设置列表页')  #
                          .ui_sleep(1)  #
                          .ui_dofun(self.step2_page_setting_list, count1)  #
                      ),  #
                      if_not_exist=lambda _: (  #
                          self.uv  #
                          .ui_print('[ step1 ]: 没有进入到了设置列表页')  #
                          .ui_dofun(lambda: self.ono_find_setting_btn_count.__setitem__(0, self.ono_find_setting_btn_count[0] + 1))  #
                          .ui_dofun(self.step_start, count1 + 1)  #
                          .ui_go_off()  # 停止后续操作
                      ),  #
                      )  #
        )

    def step2_page_setting_list(self, count3):
        (self.uv  #
         .ui_print('[ step2 ]: 进入列表项')  #
         .ui_sleep(2)  #
         .ui_print('[ step2 ]: 查询当前版本号')  #
         .ui_exist('设备 : ')  #
         .ui_dofun(self.step2_page_setting_obtain_newv)  # 获取并判断版本号, 用于触发请求
         .ui_sleep(8)  #
         .ui_print('[ step2 ]: 点击条目 [设备:xxx]')  #
         .ui_exist("设备 : ",
                   if_exist=lambda _: (  #
                       self.uv  #
                       .ui_print('[ step1-u1 ]: 找到设置按钮:,点击')  #
                       .ui_click("设备 : ")  #
                       .ui_sleep(1)  #
                       .ui_dofun(self.step3_page_normal_popup, count3)  #
                   ),  #

                   if_not_exist=lambda _: (  #
                       self.uv
                       .ui_print('[ step2-u1 ]: 滑动屏幕')  #                       #
                       .ui_swipe(0.7,0.5,0.7,0.3)
                       .ui_dofun(self.step2_page_setting_list(1))
                   ),  #

                   )
         )

    def step2_page_setting_obtain_newv(self):
        _, curtext = self.uv.ui_curtext()
        if curtext:
            self.uv.ui_print(f'[ step2 ]: 当前元素的完整版本信息是: {curtext}')
            if f'V{self.cur_version}' in curtext:
                self.uv.ui_print(f'[ step2 ]: 元素版本和当前版本变量相同, 无需交换, 版本流程正确, 直接触发后台新版本请求')
                self.exchange_version(is_exchage_version=False)  # 如果从元素中获取到的版本和当前变量设置的版本一致, 就直接触发目标变量的版本
            else:
                self.uv.ui_print(f'[ step2 ]: 元素版本和当前版本变量不一致, 需要交换版本号, 开始触发交换版本号')
                self.exchange_version(is_exchage_version=True)  # 如果从元素中获取到的版本和当前变量设置的版本不一致, 就交换版本号

    def step3_page_normal_popup(self, count4):
        (self.uv  #
         .ui_print('[ step3 ]: 休眠5秒')  #
         .ui_sleep(5)  # 需要休眠一段时间
         .ui_print('[ step3 ]: 查看弹窗')  #

         # 设置页点击升级后的提示弹窗(正常)
         .ui_exist(xp_dev_update_tip_pop,  #

                   # 弹出框
                   if_exist=lambda _: (  #
                       self.uv  #
                       .ui_print('[ step3 ]: 检测到正常的提示框, 点击确定')  #
                       .ui_click('确定')  #
                       .ui_dofun(self.step4_page_update)  #
                   ),  #

                   # 未弹出框
                   if_not_exist=lambda _: (  #
                       self.uv  #
                       .ui_print('[ step3 ]: 未找到正常的提示框, 查看是否弹出[设备蓝牙断开]提示框')  #
                       .ui_dofun(self.step3_page_nble_popup, count4)  #
                   ),  #

                   )  #

         )

    def step3_page_nble_popup(self, count5):
        (  #
            self.uv  #
            # 检测[设备蓝牙断开]提示
            .ui_exist('设备蓝牙断开',  #

                      # [设备蓝牙断开] 弹框提示
                      if_exist=lambda _: (  #

                          self.uv  #
                          .ui_print('[ step3 ]: 检测到蓝牙断开提示, 点击确定')  #
                          .ui_click('确定')  #
                          .ui_click(xp_btn_back_dev_setting_ios)  #
                          .ui_print('[ step3 ]: 刷新2次')  #
                          .ui_swipe(0.99, 0.3, 0.99, 0.7, 3)  #
                          .ui_print('[ step3 ]: 等待6秒')  #
                          .ui_sleep(6)  #
                          .ui_print('[ step3 ]: 检查蓝牙是否连接')  #
                          .ui_same(get_ble_nconn_bounds(self.uv.phone_serial)[CV_BOUNDS],  #
                                   get_png_path(get_ble_nconn_bounds(self.uv.phone_serial)[CV_EXPECT_PNGS]),  #
                                   if_same=lambda _, cstate: (  #
                                       self.uv  #
                                       .ui_print('[ step3 ]: 检测到蓝牙是未连接状态, 通过异常触发重启APP')  #
                                       .ui_print('\n\n')  #
                                       .ui_dofun(lambda: self.ono_ble_conn_count.__setitem__(0, self.ono_ble_conn_count[0] + 1))  #
                                       # .ui_dofun(self.step_start, count5 + 1)  #
                                       .ui_dofun(self._add_otest_count)  # 用例执行次数+1
                                       .ui_dofun(self.step_start, count5)  # 重新执行用例
                                       .ui_go_off()  # 继续执行用例操作
                                   ),  #
                                   if_not_same=lambda _, cstate: (self.uv  #
                                                                  .ui_print('[ step3 ]: 检测到蓝牙是连接状态, 再次执行升级操作')  #
                                                                  .ui_dofun(self.step1_page_device_detail, count5)  #
                                                                  .ui_go_off()  # 停止递归的后续操作
                                                                  ),  #
                                   )  #

                      ),  #

                      # 没有弹出[设备蓝牙断开]提示
                      if_not_exist=lambda _: (  #
                          self.uv  #
                          .ui_print('[ step3 ]: 未检测到蓝牙断开提示框和正常升级提示框, 通过异常触发重启APP')  #
                          .ui_dofun(lambda: self.ono_popup_count.__setitem__(0, self.ono_popup_count[0] + 1))  #
                          .ui_dofun(self.step_start, count5 + 1)  #
                          .ui_go_off()  # 停止递归的后续操作
                      ),  #

                      )  #
        )

    def step4_page_update(self):
        (  #
            self.uv  #
            .ui_print('[ step4 ]: 进入到升级页面')  #
            .ui_sleep(6)  #
            .ui_print('[ step4 ]: 点击[立即更新]')  #
            .ui_click('立即更新')  #
            .ui_sleep(3)  #
            .ui_dofun(self.step4_page_check_update)  #
        )

    def step4_page_check_update(self, retry=0):
        (  #
            self.uv  #
            .ui_print('[ step4 ]: == 进入升级进度监控 ==')  #
            .ui_print(f'[ step4 ]: 开始进入更新流程, 当前重试次数[{retry}]次')  #
        )

        tick = [0]
        while 0 <= tick[0] < self.OMAX_UPDATE_CHECK:
            (  #
                self.uv  #
                .ui_print(f'[ step4 ]: 检测本次更新状态第{tick}次')  #
                .ui_exist('升级过程中',  #

                          if_exist=lambda _: (  #
                              self.uv  #
                              .ui_print('[ step4 ]: 检测到更新中...')  #
                              .ui_dofun(lambda: tick.__setitem__(0, tick[0] + 1))  #
                          ),  #
                          if_not_exist=lambda _: (  #
                              self.uv  #
                              .ui_print('[ step4 ]: 没有检测到更新中...')  #
                              .ui_dofun(lambda: tick.__setitem__(0, -1))  #
                          )  #

                          )  #
                .ui_sleep(self.OPREIOD_CHECK_DURATION)  #
            )  #

        # 判断是否为超时情况
        if tick[0] == -1:
            (  #
                self.uv  #
                .ui_print('[ step4 ]: 检测到不在更新中页面...')  #
                .ui_print('[ step4 ]: 检测是否进入了其他页面')  #
                .ui_exist('更新失败',  #

                          if_exist=lambda _: (  #
                              self.uv  #
                              .ui_print(f'[ step4 ]: 检测到更新失败({self.cur_version}->{self.target_version})')  #
                              .ui_dofun(lambda: self.oota_failed_count.__setitem__(0, self.oota_failed_count[0] + 1))  #
                              .ui_dofun(self.step4_page_update_failed_retry, retry)  #
                          ),  #
                          if_not_exist=lambda _: (  #
                              self.uv  #
                              .ui_print('检测是否成功或者未知状态')  #
                              .ui_dofun(self.step4_page_update_success)  #
                          )  #

                          )  #
            )  #

        # 超过次数就认定为超时
        else:
            (  #
                self.uv  #
                .ui_print('[ step4 ]: 更新超时, 重新开启APP并再次执行用例')  #
                .ui_dofun(lambda: self.oovertime_count.__setitem__(0, self.oovertime_count[0] + 1))  #
                .ui_go_on()  #
            )

    def step4_page_update_failed_retry(self, retry):
        if retry < self.ORETRY_COUNT:  # 重试次数小于5次 -- 重试
            (  #
                self.uv  #
                .ui_print('[ step4 ]: 休眠3分钟, 等待机器恢复正常...')  #
                .ui_sleep(self.OWAIT_FAILED_RESET_TIME)  #
                .ui_print('[ step4 ]: 点击[重试]')  #
                .ui_click('重试')  #
                .ui_sleep(5)  #
                .ui_print('[ step4 ]: 点击[立即更新]')  #
                .ui_click('立即更新')  #
                .ui_print('[ step4 ]: 再次进入升级过程监控')  #
                .ui_dofun(lambda: self.oretry_count.__setitem__(0, self.oretry_count[0] + 1))  #
                .ui_dofun(lambda: self._oreport())  # 打印当前数据
                .ui_dofun(self.step4_page_check_update, retry + 1)  #
                .ui_go_off()  #
            )

        else:
            (  #
                self.uv  #
                .ui_print(f'[ step4 ]: 已经重试{self.ORETRY_COUNT}次, 依然失败, 即将退出APP')  #
                .ui_dofun(lambda: self._oreport())  # 打印当前数据
                .ui_close(f'{self.debug_pkg}')  #
                .ui_print('[ step4 ]: APP已退出')  #
                .ui_go_off()  #
            )

    def step4_page_update_success(self):
        (  #
            self.uv  #
            .ui_exist('更新成功',  #

                      if_exist=lambda _: (  #
                          self.uv  #
                          .ui_print(f'[ step4 ]: 检测到更新成功({self.cur_version}->{self.target_version})')  #
                          .ui_dofun(lambda: self.oota_success_count.__setitem__(0, self.oota_success_count[0] + 1))  #
                          .ui_print(f'[ step4 ]: 即将进入用例下一轮(目标版本: {self.target_version})')  #
                          .ui_print('[ step4 ]: 接口发起切换版本请求')  #
                          .ui_dofun(self.exchange_version)  #
                          .ui_print(f'休眠{self.OWAIT_SUCCESS_RESET_TIME}秒, 等待机器重启...')  #
                          .ui_sleep(self.OWAIT_SUCCESS_RESET_TIME)  #
                      ),  #
                      if_not_exist=lambda _: (  #
                          self.uv  #
                          .ui_print('[ step4 ]: 没有检测到更新成功, 也没检测到更新失败, APP页面异常BUG')  #
                          .ui_print('[ step4 ]: 跳过进入下一轮测试')  #
                          .ui_dofun(lambda: self.ono_no_failed_or_no_success_count.__setitem__(0, self.ono_no_failed_or_no_success_count[0] + 1))  #
                          .ui_go_on()),  #
                      )  #
        )  #

    def exchange_version(self, is_exchage_version: bool = True):
        # 如果是升级成功后, 就交换版本号
        if is_exchage_version:
            self.uv.ui_print(f'[ step4 ]: 当前版本号: {self.cur_version}, 目标版本号: {self.target_version}, 开始交换...')
            self.cur_version, self.target_version = self.target_version, self.cur_version
        else:
            self.uv.ui_print(f'[ step4 ]: 当前版本号: {self.cur_version}, 目标版本号: {self.target_version}, 不交换版本号, 只触发请求版本[{self.target_version}]...')
        # 封装请求参数
        update_url = ('https://eu.hamedata.com/ems/pressure/test/getUpdateBin?'  #
                      'type=HMM'  #
                      f'&version={self.target_version}'  #
                      '&devid=36011150534137383809442c'  #
                      '&mcu_type=control')  #
        headers = {"Content-Type": "application/json", }  # 确保指定数据类型为 JSON
        response = requests.get(update_url, headers=headers, proxies={"http": None, "https": None})
        self.uv.ui_print(f'[ step4 ]: 切换版本{"成功" if response.status_code == 200 else "失败"}, 下一次升级的目标版本为: {self.target_version}')



if __name__ == '__main__':
    def ota_callback(self):
        print("callback")
    try:
        BleOta(ocallback=ota_callback).step_start()
    except Exception as e:
        print('捕获到的异常是: ', e)
pass


