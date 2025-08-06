"""
Main Script of the IRIS System

To ensure modularity and facilitate the integration of additional components from other developers, the IRIS system follows
a modular structure. The graphical user interface (GUI) is launched through the main script, main.py, which first initializes
the main window. For each button in the top menu, a function is triggered to activate the corresponding page in the stack
widget and initialize specific scripts. These scripts generate the necessary plots and provide buttons and settings with
their corresponding functionalities.

Each of these scripts has its own backend, which makes important functions more transparent and helps separate concerns.
The following structure does not describe the directory hierarchy but rather the functional interaction between the scripts.
Each module has a main GUI script, which in turn interfaces with specialized backends.

main.py
|
|---FTIRwidgets.py
|   |---pyFTIR_pack.py
|   |---FTIR_init_dicts.py
|
|---TRIRwidgets.py
|   |---pyTRIR_pack.py
|   |---pyTRIR_bgcorr.py
|
|---TRIRviewer.py
|
|---TRIRglobalanalysis
|   |---pyTRIR_globalanalysis

GUI SCRIPTS
These scripts handle module initialization by preparing the canvas with the appropriate plot axes. At the same time,
necessary widgets from the PyQt file are initialized and assigned corresponding functions. These functions are typically
kept concise and delegate most operations to external scripts that handle the bulk of the processing.
"""
import sys
import traceback
from time import strftime,sleep
import matplotlib.pyplot as plt
#from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg,NavigationToolbar2QT
from matplotlib import cm
import matplotlib.colors as colors
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1.inset_locator import inset_axes


from PyQt6 import QtCore, QtGui, QtWidgets,uic
from PyQt6.QtMultimedia import QMediaPlayer
from PyQt6.QtMultimediaWidgets import QVideoWidget

import os
sys.path.insert(0, os.path.abspath(".venv"))

#Part for IRIS specific packages
from IRpackages.TRIR import TRIRwidgets,TRIRviewerwidgets,TRIRglobalwidget
from IRpackages.FTIR import FTIRwidgets
from IRpackages.TOOLbox import pyTool_cmos_focus


class UI(QtWidgets.QMainWindow):
    """Main class for the GUI Window at startup"""

    def updatestatusbar(self,message,time,addtolist):
        """Function to change the text in the statusbar
        
        Args:
            message (str):  Text to show in the statusbar
            time    (int):  Time in milliseconds showing the text
            addtolist (bool):   Choose to keep Text showing 

        Returns:
            nothing

        Description:
            Function shows text in the statusbar at the bottom of the gui and adds the text to a list.
            The list ist then formatted and added in the tooltip to look at commands when hovering over
            the statusbar
        """
        self.statusbar.showMessage(message, time)
        if addtolist == True:
            self.statusbarlist.append(message)
            self.statusbarlist.append("<br>")
        self.statusbar.setToolTip("<html><body style='white-space: nowrap;'>"
                                     +"<p>"+str("".join(self.statusbarlist[::-1]))+'</p>'+"</body></html>")



    def __init__(self):
        """Function to startup Gui                                                                  
        
        Args:
            
        Returns:

        Description:                                                                                -
            Function takes PYQT file and starts up the GUI. It also builds the dropdown menus for the
            individual modules and stuff
        """
        super(UI,self).__init__()
        uic.loadUi('pyqtwindowfiles/startupwindow.ui',self)
        self.statusbarlist = []
        self.statusbar = QtWidgets.QStatusBar()
        self.setStatusBar(self.statusbar)

        self.updatestatusbar('Root',3000,True)



        self.lcd = self.findChild(QtWidgets.QLCDNumber,'lcdNumber')
        print('clock running')

        def timenow():
            if stoptimer==False:
                self.timer.stop()
            time = strftime("%H:%M:%S")
            print(time)
            self.lcd.display(time)

        self.timer= QtCore.QTimer()
        self.lcd.setDigitCount(8)
        self.timer.timeout.connect(timenow)
        stoptimer=True
        self.timer.start(1000)

        #dropdownmenu die funktionen an buttons
        self.dropdown_FTIR = self.findChild(QtGui.QAction,'actionFTIR_Analysis')
        self.dropdown_FTIR.setStatusTip("This is your button")
        self.dropdown_FTIR.triggered.connect(self.change_to_FTIR)
        self.dropdown_FTIR.setShortcut('Ctrl+F')

        self.dropdown_TRIRimporter = self.findChild(QtGui.QAction,'actionimport_TRIR_data')
        self.dropdown_TRIRimporter.setStatusTip("This is your button")
        self.dropdown_TRIRimporter.triggered.connect(self.change_to_TRIR)
        self.dropdown_TRIRimporter.setShortcut('Ctrl+T')

        self.dropdown_TRIRviewer = self.findChild(QtGui.QAction,'actionTRIR_viewer')
        self.dropdown_TRIRviewer.setStatusTip("This is your button")
        self.dropdown_TRIRviewer.triggered.connect(self.change_to_TRIRviewer)
        self.dropdown_TRIRviewer.setShortcut('Ctrl+V')

        self.dropdown_focus = self.findChild(QtGui.QAction,'actionfocus_calc')
        self.dropdown_focus.setStatusTip("This is your button")
        self.dropdown_focus.triggered.connect(self.change_to_focus_calcuator)

        self.dropdown_cam = self.findChild(QtGui.QAction,'actionCam_GUI')
        self.dropdown_cam.setStatusTip("Cameratool to capture focus")
        self.dropdown_cam.triggered.connect(self.change_to_cam)

        self.dropdown_Globalanalysis = self.findChild(QtGui.QAction,'actionGlobalanalysis')
        self.dropdown_Globalanalysis.setStatusTip("only after import for now")
        self.dropdown_Globalanalysis.triggered.connect(self.change_to_Globalanalysis)
        self.dropdown_Globalanalysis.setShortcut('Ctrl+G')

        self.show()

    

    def change_to_FTIR(self):
        """Function to call the FTIR module hidden in IRpackages/FTIR/FTIRwidgets.py                                                              
        
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.dropdown_FTIR.setEnabled(False)
        self.dropdown_TRIRimporter.setEnabled(True)
        self.updatestatusbar('changing to FTIR module...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page_FTIR = self.findChild(QtWidgets.QWidget, 'pageFTIRviewer')
        self.stacker.setCurrentWidget(self.page_FTIR)
        FTIRwidgets.FTIR_widgets_.initer(self)


    def change_to_TRIR(self):
        """Function to call the TRIR module hidden in IRpackages/TRIR/TRIRwidgets.py                                                             
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.dropdown_TRIRimporter.setEnabled(False)
        self.dropdown_FTIR.setEnabled(True)
        self.updatestatusbar('changing to TRIR import module...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page_trir_importer = self.findChild(QtWidgets.QWidget, 'pageTRIRimporter')
        self.stacker.setCurrentWidget(self.page_trir_importer)
        TRIRwidgets.TRIR_widgets_defining.initer(self)


    def change_to_TRIRviewer(self):
        """Function to call the TRIRviewer  hidden in IRpackages/TRIR/TRIRviewerwidgets.py                                                              
        
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.dropdown_TRIRviewer.setEnabled(False)
        self.dropdown_TRIRimporter.setEnabled(True)
        self.dropdown_FTIR.setEnabled(True)
        self.updatestatusbar('changing to TRIR viewer...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page_trir_viewer = self.findChild(QtWidgets.QWidget, 'pageTRIRviewer')
        self.stacker.setCurrentWidget(self.page_trir_viewer)
        TRIRviewerwidgets.TRIRviewer_widgets_defining.initer(self)

    def change_to_Globalanalysis(self):
        """Function to call the TRIR module hidden in IRpackages/TRIR/TRIRwidgets.py                                                             
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.dropdown_TRIRimporter.setEnabled(True)
        self.dropdown_FTIR.setEnabled(True)
        self.updatestatusbar('changing to TRIR import module...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page = self.findChild(QtWidgets.QWidget, 'globalanalysis')
        self.stacker.setCurrentWidget(self.page)
        TRIRglobalwidget.TRIR_glotar.initer(self)

    def change_to_focus_calcuator(self):
        """Function to call the tool module hidden in IRpackages/TOOLbox/pyTool_cmos_focus.py                                                              
        
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.updatestatusbar('TOOl to calculate beam waist via gaussian fits...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page_trir_viewer = self.findChild(QtWidgets.QWidget, 'focuscalc')
        self.stacker.setCurrentWidget(self.page_trir_viewer)
        pyTool_cmos_focus.focus_calc.initer(self)


    def change_to_cam(self):
        """Function to call the Cam tool to measure the Focus size in the setup                                                             
        
        Args:
            
        Returns:

        Description:                                                                                -
            Changes the PYQT Stacked Widget 'stacker' to the wanted module page. These functions must
            be defined for each module and page you want to be able to open
        """
        self.timer.stop()
        self.updatestatusbar('measure focus Tool...',0,False)
        self.stacker =  self.findChild(QtWidgets.QStackedWidget,'stacker')
        self.page_cam = self.findChild(QtWidgets.QWidget,'CamUI')
        self.stacker.setCurrentWidget(self.page_cam)
        pyCAM.CAM_GUI.initer(self)





def error_handler(etype, value, tb):
    """Error handling Function                                                           

        Description:                                                                                -
            This function defines how python handles ERRORs. This is especially important since 
            normally Python closes all GUI Windows at any error. It is convienient to avoid since 
            errors happen (for axample clicking at the wrongfile at import)
        """
    error_msg = ''.join(traceback.format_exception(etype, value, tb))
    # do something with the error message, for example print it 
    print(error_msg)


def INITIALIZE():
    """Intialization                                                         

        Description:                                                                                -
            This function starts everything, sets error handling and starts the application
        """
    sys.excepthook = error_handler 
    app = QtWidgets.QApplication(sys.argv)
    UIWindow=UI()
    UIWindow.show()
    sys.exit(app.exec())



INITIALIZE()

 
