
def pre_stop_app_record(r, dev, cfg_dict):
    """
    正常退出 (停止app + 停止录屏)

    :param r: 录屏对象
    :param dev: 设备对象
    :param cfg_dict: 配置参数
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名

    # 停止app
    prints(f"{ll} <prepare> [{phone_serial}] 正在退出APP [{app_pkg}]... {ll}")
    stop_app_ios()
    # 停止录屏
    prints(f"{ll} <prepare> [{phone_serial}] 停止录屏... {ll}")
    # r.stop_recording()
def stop_app_ios():
    connect_device("iOS:///127.0.0.1:8100")
    c = wda.USBClient()
    c.session("com.hamedata.marstek")