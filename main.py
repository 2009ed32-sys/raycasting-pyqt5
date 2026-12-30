import sys, subprocess, os

from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *

GUI_FILE_NAME = 'gui'
subprocess.run([
	sys.executable,          
	'-m', 'PyQt5.uic.pyuic', 
	'-x', f'{GUI_FILE_NAME}.ui', 
	'-o', f'{GUI_FILE_NAME}.py'
])

from gui import Ui_MainWindow
from myimgthread import *

class Form(QMainWindow, Ui_MainWindow):
	send_command = pyqtSignal(set)
	def __init__(self):
		super().__init__()
		self.setupUi(self)
		self.keys = set()
		self.mythread = MyThread(self.keys, self.lblImg.width(), self.lblImg.height())
		self.mythread.send_command.connect(self.handle_command)
		self.btnstart.clicked.connect(self.start_click)
		self.btnstop.clicked.connect(self.pause_click)
		self.lblImg.setText('background-color: red')
		for b in self.findChildren(QPushButton):
			b.setFocusPolicy(Qt.NoFocus)
		self.setFocusPolicy(Qt.StrongFocus)
		self.setFocus()

	def handle_command(self,q) :
		pixmap=QPixmap.fromImage(q)
		self.lblImg.setPixmap(pixmap)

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