from PyQt5.QtCore import QThread, pyqtSignal, Qt, QElapsedTimer
from PyQt5.QtGui import QImage
from funct import *

class MyThread(QThread):
    send_IMG = pyqtSignal(QImage)
    send_CMD = pyqtSignal(tuple)
    def __init__(self,keys, W, H):
        super().__init__()
        self.running = False
        self.world = worldmap
        self.player = Player()
        self.enemy = Enemy()
        self.key = Key()
        self.clearpoint = ClearPoint()
        self.enemy.rand_obj_pos_init(self.player)
        self.key.rand_obj_pos_init(self.player)
        self.clearpoint.rand_obj_pos_init(self.player)
        self.enemy.obj_pos()
        self.key.obj_pos()
        self.clearpoint.obj_pos()
        self.renderer = Renderer(W,H)
        self.keys = keys
        self.clock = QElapsedTimer()
        self.clock.start()

    def run(self):
        self.running=True
        while self.running:
            dt = min(self.clock.restart() / 1000, 0.05)
            forward = self.moving(Qt.Key_W, Qt.Key_S)
            side = self.moving(Qt.Key_D, Qt.Key_A)
            turn = self.moving(Qt.Key_Right, Qt.Key_Left)
            self.player.update(self.world, forward, side, turn, dt)
            self.enemy.update(self.world, self.player, dt)
            die = self.enemy.obj_get(self.player)
            keyobj = self.key.obj_get(self.player)
            clearobj = self.clearpoint.obj_get(self.player,self.key)
            self.renderer.render(self.world, self.player, self.enemy,self.key,self.clearpoint)
            qf = self.renderer.frame
            h,w,c = qf.shape
            q = QImage(qf.data, w, h, w*c, QImage.Format_RGB888)
            cmdinfo = keyobj,clearobj,die
            self.send_IMG.emit(q.copy())
            print(die)
            self.send_CMD.emit(cmdinfo)
            self.msleep(5) 

    def stop(self):
        self.running = False

    def is_running(self):
        return self.running

    def moving(self, plus, minus) :
        return (plus in self.keys) - (minus in self.keys)
    