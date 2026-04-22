import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/cuttle/Desktop/Project/chapt8/plugins_practice/install/firstrobot_application'
