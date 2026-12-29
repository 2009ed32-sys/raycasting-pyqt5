import sys, subprocess, os
import math

from PyQt5.QtCore import Qt, QTimer, QElapsedTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QApplication, QMainWindow

# 어디서 실행해도 gui.ui를 찾도록 이 파일이 있는 폴더로 이동
os.chdir(os.path.dirname(os.path.abspath(__file__)))

GUI_FILE_NAME = 'gui'
subprocess.run([
	sys.executable,
	'-m', 'PyQt5.uic.pyuic',
	'-x', f'{GUI_FILE_NAME}.ui',
	'-o', f'{GUI_FILE_NAME}.py'
])
from gui import Ui_MainWindow
from raycast import Player, Renderer, worldmap


class Form(QMainWindow, Ui_MainWindow):
	def __init__(self):
		super().__init__()
		self.setupUi(self)

		self.world = worldmap
		self.player = Player()
		self.renderer = Renderer(self.lblImg.width(), self.lblImg.height())
		self.keys = set()		# 지금 눌려 있는 키

		self.clock = QElapsedTimer()
		self.clock.start()
		self.timer = QTimer(self)
		self.timer.timeout.connect(self.tick)
		self.timer.start(16)		# 약 60fps

	# 매 프레임: 입력 -> 이동 -> 그리기
	def tick(self):
		# 창이 잠깐 멈췄을 때 한 번에 벽을 뚫고 가지 않도록 최대 0.05초
		dt = min(self.clock.restart() / 1000, 0.05)

		forward = self.axis(Qt.Key_W, Qt.Key_S)
		side = self.axis(Qt.Key_D, Qt.Key_A)
		turn = self.axis(Qt.Key_Right, Qt.Key_Left)

		self.player.update(self.world, forward, side, turn, dt)
		self.draw()

	# plus 키만 눌리면 1, minus 키만 눌리면 -1, 둘 다거나 없으면 0
	def axis(self, plus, minus):
		return (plus in self.keys) - (minus in self.keys)

	def draw(self):
		frame = self.renderer.render(self.world, self.player)
		H, W, _ = frame.shape
		image = QImage(frame.data, W, H, W * 3, QImage.Format_RGB888)
		self.lblImg.setPixmap(QPixmap.fromImage(image))

		p = self.player
		deg = math.degrees(p.angle) % 360
		self.lblPos.setText(f'x {p.x:.1f}   y {p.y:.1f}   {deg:.0f}°')

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.close()
		elif not event.isAutoRepeat():
			self.keys.add(event.key())

	def keyReleaseEvent(self, event):
		if not event.isAutoRepeat():
			self.keys.discard(event.key())

	# 다른 창으로 넘어가면 키를 뗀 신호가 안 오므로 직접 비워 준다
	def changeEvent(self, event):
		if event.type() == event.ActivationChange and not self.isActiveWindow():
			self.keys.clear()
		super().changeEvent(event)


if __name__ == '__main__':
	app = QApplication(sys.argv)
	w = Form()
	w.show()
	sys.exit(app.exec())
