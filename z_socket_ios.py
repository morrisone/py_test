import asyncio
import socket
import json
import threading
# import wda
local_ip = '192.168.39.208'
local_port = 65432

class SocketServer:
    def __init__(self, host=local_ip, port=local_port):
        self.HOST = host
        self.PORT = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.HOST, self.PORT))
        self.server_socket.listen(128)
        # self.c = wda.USBClient()
        self.json_data = None
        self.callback = None
        print(f'Serving HTTP on {self.HOST} port {self.PORT}...')

    # async def your_async_function(self):
    #     self.c.session("com.hame.test.BlueAndWifiInfo")
    #     await asyncio.sleep(5)
    #     print("这是在延时 5 秒后的输出。")
    #     self.c.app_terminate("com.hame.test.BlueAndWifiInfo")

    def run(self):
        # asyncio.run(self.your_async_function())
        while True:
            client_socket, addr = self.server_socket.accept()
            data = client_socket.recv(1024)
            print('Received:', data.decode())
            response = b'HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nHello, World!'
            self.json_data = data
            client_socket.sendall(response)
            self.perform_operation()
            if data:
                json_data = json.loads(data.decode())
                self.json_data = data
                self.perform_operation()
            client_socket.close()

    def set_callback(self, callback):
        self.callback = callback

    def perform_operation(self):
        # 模拟一些操作，然后调用回调函数
        result = self.json_data
        if self.callback:
            self.callback(result)

    def callback_function(self, result):
        json_obj = json.loads(result)
        print(f"Callback function called with result: {json_obj}")

def worker_function():
    server = SocketServer()
    server.set_callback(server.callback_function)
    server.run()
if __name__ == '__main__':
    server = SocketServer()
    server.set_callback(server.callback_function)
    server.run()

    # worker_function()

    # # 创建子线程
    # thread = threading.Thread(target=worker_function)
    #
    # # 启动子线程
    # thread.start()
    #
    # print("主线程继续执行其他任务。")
    #
    # # 等待子线程执行完毕（可选）
    # thread.join()
    #
    # print("主线程在子线程执行完毕后继续执行。")


