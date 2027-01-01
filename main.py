import sys, subprocess, os

from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *

GUI_FILE_NAME = 'gui'
IMAGE_DIR = r'./images/'
SAVE_TXT = r'save.txt'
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
		self.lblImg.lower()
		self.keys = set()
		self.keyobj = 0
		self.clear=0
		self.die = 0
		self.poslist=[]
		self.loadstart=0
		self.mythread = MyThread(self.keys, self.lblImg.width(), self.lblImg.height(),self.poslist)
		self.thread_started = 0
		self.after_clear_click=0

		self.mythread.send_IMG.connect(self.handle_command)
		self.mythread.send_CMD.connect(self.object_command)
		self.mythread.send_POS.connect(self.pos_command)
		self.btnstart.clicked.connect(self.start_click)
		self.btnload.clicked.connect(self.load_click)
		self.btnpause.clicked.connect(self.pause_click)
		self.btnresume.clicked.connect(self.resume_click)
		self.btnsave.clicked.connect(self.save_click)
		self.btnexit.clicked.connect(self.exit_click)
		self.keyimg = QImage(IMAGE_DIR+'key.png').scaled(self.lblKey.width(),self.lblKey.height())
		self.clearimg = QImage(IMAGE_DIR+'clear.png').scaled(self.lblImg.width(),self.lblImg.height())
		self.dieimg = QImage(IMAGE_DIR+'die.png').scaled(self.lblImg.width(),self.lblImg.height())
		self.startimg = QImage(IMAGE_DIR+'start.png').scaled(self.lblImg.width(),self.lblImg.height())

		self.btnresume.setVisible(False)
		self.btnpause.setVisible(False)
		self.btnsave.setVisible(False)

		self.lblImg.setPixmap(QPixmap.fromImage(self.startimg))

		for b in self.findChildren(QPushButton):
			b.setFocusPolicy(Qt.NoFocus)
		self.setFocusPolicy(Qt.StrongFocus)
		self.setFocus()

	def start_thread(self,poslist) :
		self.mythread = MyThread(self.keys, self.lblImg.width(), self.lblImg.height(),poslist)
		self.mythread.send_IMG.connect(self.handle_command)
		self.mythread.send_CMD.connect(self.object_command)
		self.mythread.send_POS.connect(self.pos_command)

	def handle_command(self,q) :
		if not(self.clear or self.die) :
			pixmap=QPixmap.fromImage(q)
			self.lblImg.setPixmap(pixmap)			

	def object_command(self,cmdinfo) :
		keyobj,clearobj,die = cmdinfo
		if die :
			self.mythread.stop()
			self.mythread.wait()
			self.mythread.disconnect()
			self.die=1
			self.thread_started = 0
			self.menu2exit()

			self.lblKey.clear()
			self.lblImg.setPixmap(QPixmap.fromImage(self.dieimg))
			self.after_clear_click=1

		if keyobj : 
			self.lblKey.setPixmap(QPixmap.fromImage(self.keyimg))
			self.keyobj=1
		if clearobj and self.keyobj: 
			self.clear = 1
			self.mythread.stop()
			self.mythread.wait()
			self.mythread.disconnect()
			self.thread_started=0
			self.menu2exit()
			self.lblKey.clear()
			self.lblImg.setPixmap(QPixmap.fromImage(self.clearimg))
			self.after_clear_click=1

	def pos_command(self,poslist) :
		self.poslist = poslist

	def start_click(self) :
		if self.mythread.is_running() :
			print('already start')
			return
		self.start_thread([])
		self.mythread.start()
		self.thread_started = 1
		self.menu1close()

	def pause_click(self) :
		self.mythread.stop()
		self.menu2open()

	def resume_click(self) :
		self.mythread.start()
		self.menu2close()

	def exit_click(self):
		if self.thread_started:
			self.mythread.wait()
			self.mythread.disconnect()
			self.thread_started=0

			self.menu2close()
			self.menu1open()
			self.lblKey.clear()
			self.lblImg.setPixmap(QPixmap.fromImage(self.startimg))

		else :
			self.close()

	def save_click(self):
		with open(SAVE_TXT,'w') as f :
			f.write(str(self.poslist))
		self.mythread.stop()
		self.mythread.wait()
		self.mythread.disconnect()		
		self.menu2close()
		self.menu1open()

		self.lblKey.clear()
		self.lblImg.setPixmap(QPixmap.fromImage(self.startimg))
	
	def load_click(self) :
		with open(SAVE_TXT,'r') as f :
			poslist = eval(f.read())
		self.start_thread(poslist)
		if self.mythread.key.get :
			self.keyobj = 1
			self.lblKey.setPixmap(QPixmap.fromImage(self.keyimg))
		self.mythread.start()
		self.thread_started = 1
		self.menu1close()

	def after_end_press1(self) :
		if not self.after_clear_click :	
			return
		self.after_clear_click = 0
		self.keyobj = 0
		self.clear = 0
		self.die = 0
		self.menu2close()
		self.menu1open()
		self.lblImg.setPixmap(QPixmap.fromImage(self.startimg))

	def after_end_press2(self) :
		if not self.after_clear_click :	
			return
		self.after_clear_click = 0
		self.keyobj = 0

		if self.clear :
			self.clear = 0
			self.menu2close()
			self.menu1open()
			self.lblImg.setPixmap(QPixmap.fromImage(self.startimg))

		elif self.die:
			self.die=0
			self.start_thread([])
			self.mythread.start()
			self.thread_started = 1
			self.menu2close()

	def menu2open(self):
		self.btnpause.setVisible(False)
		self.btnresume.setVisible(True)
		self.btnsave.setVisible(True)
		self.btnexit.setVisible(True)

	def menu2close(self):
		self.btnpause.setVisible(True)
		self.btnresume.setVisible(False)
		self.btnsave.setVisible(False)
		self.btnexit.setVisible(False)

	def menu2exit(self):
		self.btnpause.setVisible(False)
		self.btnresume.setVisible(False)
		self.btnsave.setVisible(False)
		self.btnexit.setVisible(False)	

	def menu1open(self):
		self.btnstart.setVisible(True)
		self.btnload.setVisible(True)
		self.btnexit.setVisible(True)
		self.btnpause.setVisible(False)

	def menu1close(self) :
		self.btnstart.setVisible(False)
		self.btnload.setVisible(False)
		self.btnexit.setVisible(False)
		self.btnpause.setVisible(True)

	def keyPressEvent(self, event):
		if event.isAutoRepeat():
			return
		elif event.key() == Qt.Key_1 :
			self.after_end_press1()
		elif event.key() == Qt.Key_2 :
			self.after_end_press2()
		else : 
			self.keys.add(event.key())

	def keyReleaseEvent(self, event):
		if not event.isAutoRepeat():
			self.keys.discard(event.key())

if __name__ == '__main__':
	app = QApplication(sys.argv)
	w = Form()
	w.show()
	sys.exit(app.exec())