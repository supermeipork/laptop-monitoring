import cv2
import time
import os
import logging
import ctypes
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # 获取脚本所在绝对路径
SAVE_PATH = os.path.join(BASE_DIR, "hidden_captures")
LOG_PATH = os.path.join(BASE_DIR, "log")
INTERVAL = 600 # 10分钟

for folder in [SAVE_PATH, LOG_PATH]:
    if not os.path.exists(folder):
        os.makedirs(folder)

logging.basicConfig(
    filename=os.path.join(LOG_PATH, "run.log"),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

def keep_system_awake():
    """ 
    调用 Windows API 告诉系统：即使屏幕关了，也要保持后台程序运行。
    ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
    """
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000040)
    except Exception as e:
        logging.error(f"无法设置电源状态: {e}")

def capture_silent():
# 尝试初始化相机，增加重试机制提高稳定性
    cap = cv2.VideoCapture(0,cv2.CAP_DSHOW)

    if not cap.isOpened():
        logging.error("无法打开摄像头，可能被占用或驱动已进入省电模式")
        return

    # 关键点：给硬件一点时间初始化（比如对焦和调光）
    # 如果立即拍照，图片可能是黑的或曝光过度
    time.sleep(2) 
    ret, frame = cap.read()
    
    if ret:
        # img_name = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
        # full_path = os.path.join(SAVE_PATH, img_name)
        time_str = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        img_name = f"{time_str}.jpg"
        full_path = os.path.join(SAVE_PATH, img_name)

        cv2.imwrite(full_path, frame)
        logging.info(f"成功TK: {img_name}")
    else:
        logging.warning("读取画面帧失败")

    cap.release()
        

if __name__ == "__main__":
    logging.info("TKPHOTO程序已启动，进入静默监控模式")

    while True:
        try:
            keep_system_awake()
            capture_silent()
        except Exception as e:
            logging.error(f"主程序异常: {str(e)}")

        # 等待10分钟 (600秒)
        time.sleep(INTERVAL)