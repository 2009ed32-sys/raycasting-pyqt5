from PyQt5.QtWidgets import QFrame
from PyQt5.QtCore import *


class MyFrame(QFrame):
    press1 = pyqtSignal()
    press2 = pyqtSignal()	
    def __init__(self, parent=None):
        super().__init__(parent)
        

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F1:
            print('1')
            self.press1.emit()

        elif event.key() == Qt.Key_F2:
            self.press2.emit()
            print('right')
        else:
            super().keyPressEvent(event)
        super().keyPressEvent(self,event)
    
    def keyReleaseEvent(self, event):
        print('good')
        QFrame.keyReleaseEvent(self,event)