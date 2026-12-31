import sys, subprocess

from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *

GUI_FILE_NAME = 'gui'
IMAGE_DIR = r'./images/'
subprocess.run([
	sys.executable,          
	'-m', 'PyQt5.uic.pyuic', 
	'-x', f'{GUI_FILE_NAME}.ui', 
	'-o', f'{GUI_FILE_NAME}.py'
])

from gui import Ui_MainWindow
from myimgthread import *

class Form(QMainWindow, Ui_MainWindow):
	def __init__(self):
		super().__init__()
		self.setupUi(self)
		self.keys = set()
		self.keyobj = 0
		self.clear=0
		self.mythread = MyThread(self.keys, self.lblImg.width(), self.lblImg.height())
		self.mythread.send_IMG.connect(self.handle_command)
		self.mythread.send_CMD.connect(self.object_command)
		self.btnstart.clicked.connect(self.start_click)
		self.btnstop.clicked.connect(self.pause_click)
		self.lblImg.setText('background-color: red')
		self.lblKey.setText('nothing')
		self.keyimg = QImage(IMAGE_DIR+'key.png').scaled(self.lblKey.width(),self.lblKey.height())
		self.clearimg = QImage(IMAGE_DIR+'clear.png').scaled(self.lblImg.width(),self.lblImg.height())
		self.Dieimg = QImage(IMAGE_DIR+'die.png').scaled(self.lblImg.width(),self.lblImg.height())
		for b in self.findChildren(QPushButton):
			b.setFocusPolicy(Qt.NoFocus)
		self.setFocusPolicy(Qt.StrongFocus)
		self.setFocus()

	def handle_command(self,q) :
		if not self.clear :
			pixmap=QPixmap.fromImage(q)
			self.lblImg.setPixmap(pixmap)
		else :
			self.mythread.stop()
			self.lblImg.setPixmap(QPixmap.fromImage(self.clearimg))
			self.lblKey.setText("") 
			self.clear = 0
			self.keyobj = 0

	def object_command(self,cmdinfo) :
		keyobj,clearobj,die = cmdinfo
		if die :
			self.mythread.stop()
			self.lblKey.clear()
			self.lblImg.setText("you died")

		if keyobj : 
			self.lblKey.setPixmap(QPixmap.fromImage(self.keyimg))
			self.keyobj=1
		if clearobj and self.keyobj: 
			self.clear = 1

	def start_click(self) :
		if self.mythread.is_running() :
			print('already start')
			return
		self.mythread.start()

	def pause_click(self) :
		if self.mythread.is_running() :
			self.mythread.stop()
		else : 
			print('not running')

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.close()
		elif not event.isAutoRepeat():
			self.keys.add(event.key())

	def keyReleaseEvent(self, event):
		if not event.isAutoRepeat():
			self.keys.discard(event.key())

if __name__ == '__main__':
	app = QApplication(sys.argv)
	w = Form()
	w.show()
	sys.exit(app.exec())