# 在设备信息页弹出的固件升级选项
checkbox_in_dev_detail_update_dialog = '//*[@resource-id="android:id/content"]/android.widget.FrameLayout[1]/android.widget.FrameLayout[1]/android.view.View[1]/android.view.View[1]/android.view.View[1]/android.view.View[1]/android.view.View[3]'
btn_back_dev_manager_ios = '//Window/Other[1]/Other[1]/Other[1]/Other[1]/Other[2]/Other[2]/Other[2]/Other[2]/Button[1]'
xp_checkbox_in_dev_detail_update_dialog = '//*[@resource-id="android:id/content"]/android.widget.FrameLayout[1]/android.widget.FrameLayout[1]/android.view.View[1]/android.view.View[1]/android.view.View[1]/android.view.View[1]/android.view.View[3]'
# 设备信息页的设备名称
xp_dev_title = '//*[@content-desc="ceshi_dev"]'

# 设备信息页的蓝牙图标位置
def get_ble_nconn_bounds(phone_adb_serial):
    ble_conn_map = {  #
        'R5CRB2Z60HR': {  # 三星flip3
            'bounds': [30, 300, 66, 336],  # 边界
            'expect_pngs': ['ble_state_nconn.png'],  # 待识别图片(未连接)
        },  #
        'R5CTC1AYNAT': {  # 三星flip4
            'bounds': [30, 300, 66, 336],  # 边界
            'expect_pngs': ['ble_state_nconn.png'],  # 待识别图片(未连接)
        },  #
        '7t55jn7p9dsoxslv': {  # 红米10X
            'bounds': [30, 275, 66, 311],  # 边界
            'expect_pngs': ['ble_state_nconn.png'],  # 待识别图片(未连接)
        },  #
        '8924bccc': {  # 小米14
            'bounds': [33, 300, 73, 340],  # 边界
            'expect_pngs': ['ble_state_nconn_xiaomi14.png'],  # 待识别图片(未连接)
        },  #
    }
    return ble_conn_map[phone_adb_serial]

# 设备信息页的配网图标
def get_mqtt_nconn_bounds(phone_adb_serial):
    mqtt_conn_map = {  #
        'R5CRB2Z60HR': {  # 三星flip3
            'bounds': [30, 2117, 210, 2297],  # 边界
            'expect_pngs': ['mqtt_state_nconn.png'],  # 待识别图片(未连接)
        },  #
        'R5CTC1AYNAT': {  # 三星flip4
            'bounds': [30, 2117, 210, 2297],  # 边界
            'expect_pngs': ['mqtt_state_nconn.png'],  # 待识别图片(未连接)
        },  #
        '7t55jn7p9dsoxslv': {  # 红米10X
            'bounds': [28, 1975, 193, 2140],  # 边界
            'expect_pngs': ['mqtt_state_nconn_redmi10x.png'],  # 待识别图片(未连接)
        },  #
        '8924bccc': {  # 小米14
            'bounds': [30, 2214, 210, 2394],  # 边界
            'expect_pngs': ['mqtt_state_nconn.png'],  # 待识别图片(未连接)
        },  #
    }
    return mqtt_conn_map[phone_adb_serial]

# 设备信息页的右上角设置按钮图标
def get_setting_icon(phone_adb_serial):
    setting_icon_map = {  #
        'R5CRB2Z60HR': {  # 三星flip3
            'bounds': [900, 198, 1020, 273],  # 边界
            'expect_pngs': ['setting_icon.png'],  # 待识别图片
        },  #
        'R5CTC1AYNAT': {  # 三星flip4
            'bounds': [900, 198, 1020, 273],  # 边界
            'expect_pngs': ['setting_icon.png'],  # 待识别图片
        },  #
        '7t55jn7p9dsoxslv': {  # 红米10X
            'bounds': [915, 183, 1025, 252],  # 边界
            'expect_pngs': ['setting_icon_redmi10x.png'],  # 待识别图片
        },  #
        '8924bccc': {  # 小米14
            'bounds': [1020, 201, 1140, 276],  # 边界
            'expect_pngs': ['setting_icon.png'],  # 待识别图片
        },  #
    }
    return setting_icon_map[phone_adb_serial]

# 设置页点击升级后的提示弹窗(正常)
xp_dev_update_tip_pop = "2如果升级过程失败,只需重启App重新升级即可恢复。"
# 升级失败的弹窗
xp_dev_last_update_fail_pop = """OTA升级失败，请点击下面按钮进入设置界面,点击设备版本号，重新OTA升级"""

#首页设置按钮
xp_dev_detail_setting_btn_u1_ios = '//Window/Other[1]/Other[1]/Other[1]/Other[1]/Other[2]/Other[2]/Other[2]/Image[1]'

#iOS 设置页面返回按钮
xp_btn_back_dev_setting_ios = '//Window[1]/Other[1]/Other[1]/Other[1]/Other[1]/Other[2]/Other[2]/Other[2]/Other[2]/Image[1]'
# 请输入设备的名称 的编辑框
xp_dev_name_edit = '//android.widget.EditText'
