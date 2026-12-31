from PyQt5.QtCore import QThread, pyqtSignal, Qt, QElapsedTimer
from PyQt5.QtGui import QImage
from funct import *

class MyThread(QThread):
    send_IMG = pyqtSignal(QImage)
    send_CMD = pyqtSignal(tuple)
    send_POS = pyqtSignal(list)
    def __init__(self,keys, W, H,poslist_init):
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
        self.poslist_init = poslist_init
        if poslist_init :
            self.player.x,self.player.y,self.player.angle = self.poslist_init[0]
            self.enemy.x,self.enemy.y=self.poslist_init[1]
            self.clearpoint.x,self.clearpoint.y=self.poslist_init[2]
            self.key.x,self.key.y,self.key.get = self.poslist_init[3]
            if self.key.get :		# 이미 먹은 열쇠는 안 보이게
                self.key.objimg = np.zeros((100, 100, 4), dtype=np.uint8)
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
            poslist = [(int(self.player.x),int(self.player.y), self.player.angle),
                       (int(self.enemy.x),int(self.enemy.y)),
                       (int(self.clearpoint.x),int(self.clearpoint.y)),
                       (int(self.key.x),int(self.key.y),self.key.get)]
            self.send_IMG.emit(q.copy())
            self.send_CMD.emit(cmdinfo)
            self.send_POS.emit(poslist)
            self.msleep(4) 

    def stop(self):
        self.running = False

    def close(self) :
        self.destroyed = True

    def is_running(self):
        return self.running

    def moving(self, plus, minus) :
        return (plus in self.keys) - (minus in self.keys)
    