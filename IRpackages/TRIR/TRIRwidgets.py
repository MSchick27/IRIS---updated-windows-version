

import sys
import numpy as np
from time import strftime,sleep
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg,NavigationToolbar2QT
from matplotlib import cm
import matplotlib.colors as colors
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from matplotlib.colorbar import Colorbar

from matplotlib.ticker import ScalarFormatter

from PyQt6 import QtCore, QtGui, QtWidgets,uic

#own packages
from IRpackages.TRIR import pyTRIR_pack,pyTRIR_bgcorr
#from scipy.special import linestyle


def getjsonfile():
    return jsondataset


class TRIR_widgets_defining():
    def initer(instance):
        print('building TRIR module with instance as self variable')
        '''this part is added to build the plotting canvas inside the ui'''
        #Frame for the canvas
        instance.TRIRcanvasframe = instance.findChild(QtWidgets.QFrame,'TRIRcanvas')
        #Canvas
        if 'CheckerTRIR' in locals() or 'CheckerTRIR' in globals():
            print("no need to regenerate canvas")
        else:
            print("building canvas")
            global CheckerTRIR
            CheckerTRIR=1
            instance.horizontalLayout= QtWidgets.QVBoxLayout(instance.TRIRcanvasframe)
            instance.horizontalLayout.setObjectName('canvas_h_layout')
            #the canvas
            instance.fig = plt.figure(0,figsize=(10, 10))
            plt.rc('font', size=10) #controls default text size
            plt.rcParams['xtick.major.pad']='1'
            plt.rcParams['ytick.major.pad']='1'

            instance.grid = instance.fig.add_gridspec(11, 11, hspace=0.01, wspace=0.01,bottom=0.09,top=0.95,left=0.05,right=0.95)
            instance.data_ax = instance.fig.add_subplot(instance.grid[0:3, 0:3])
            #instance.data_ax.set_xlabel('time [ps]',labelpad=.1)
            instance.data_ax.set_title('raw',pad=.1)
            instance.data_ax_CBAR = instance.fig.add_subplot(instance.grid[0:3, 3:4])
            ll, bb, ww, hh = instance.data_ax_CBAR.get_position().bounds
            instance.data_ax_CBAR.set_position([ll, bb, ww * 0.2, hh * 1])
            instance.bg_ax = instance.fig.add_subplot(instance.grid[0:3, 5:8],sharey=instance.data_ax,sharex=instance.data_ax)
            instance.bg_ax.set_title('background',pad=.1)
            #instance.bg_ax_CBAR = instance.fig.add_subplot(instance.grid[0:3, 6:7])
            #ll, bb, ww, hh = instance.bg_ax_CBAR.get_position().bounds
            #instance.bg_ax_CBAR.set_position([ll, bb, ww * 0.2, hh * 1])
            instance.rms_bg_ax = instance.fig.add_subplot(instance.grid[0:3, 9:10])
            instance.rms_bg_ax.set_title('std deviation',pad=.1)
            instance.rms_bg_ax.set_xlabel('scans',labelpad=.1)
            instance.rms_bg_ax.set_ylabel('pixels',labelpad=.1)
            instance.stdmeanperdelay_ax_CBAR = instance.fig.add_subplot(instance.grid[0:3, 10:11])
            ll, bb, ww, hh = instance.stdmeanperdelay_ax_CBAR.get_position().bounds
            instance.stdmeanperdelay_ax_CBAR.set_position([ll, bb, ww*0.2, hh*1])
            instance.noise_ax = instance.fig.add_subplot(instance.grid[4:7, 0:3])
            instance.noise_ax_CBAR = instance.fig.add_subplot(instance.grid[4:7, 3:4])
            ll, bb, ww, hh = instance.noise_ax_CBAR.get_position().bounds
            instance.noise_ax_CBAR.set_position([ll, bb, ww*0.2, hh*1])
            #instance.noise_ax.set_title('noise',pad=.1)
            instance.noise_ax.set_xlabel('scans',labelpad=.1)
            instance.noise_ax.set_ylabel('pixels',labelpad=.1)
            instance.noiseall_ax = instance.fig.add_subplot(instance.grid[8:11, 0:3])
            instance.noiseall_ax.set_title('trace of all scans',pad=.1)
            instance.noiseall_ax.set_xlabel('scans',labelpad=.1)
            instance.noiseall_ax.set_ylabel('Pixels',labelpad=.1)
            instance.diff_ax = instance.fig.add_subplot(instance.grid[4:11, 5:11],sharey=instance.data_ax,sharex=instance.data_ax)
            instance.diff_ax.set_title('Diff Signal',pad=.1)
            instance.diff_ax.set_xlabel('time',labelpad=.1)
            instance.diff_ax.set_ylabel('wn',labelpad=.1)
        
            instance.canvas = FigureCanvasQTAgg(instance.fig) 
            instance.toolbar= NavigationToolbar2QT(instance.canvas,instance.TRIRcanvasframe)


            #add canvas to widget
            instance.horizontalLayout.addWidget(instance.canvas)
            instance.horizontalLayout.addWidget(instance.toolbar)


        #adding relevance to buttons (commands)
        instance.TRIRimportbutton = instance.findChild(QtWidgets.QPushButton,'TRIRimport')
        instance.TRIRimportbutton.clicked.connect(lambda:TRIR_widgets_defining.TRIRimportfunc(instance))
        instance.TRIRimportbutton.setShortcut('Ctrl+I')
        instance.TRIRimportbutton.setToolTip('Shortcut: Ctrl+ I')
        instance.TRIRcombobox = instance.findChild(QtWidgets.QComboBox,'TRIRcombobox')

        instance.TRIRreloadbutton = instance.findChild(QtWidgets.QPushButton,'reloadbutton')
        instance.TRIRreloadbutton.clicked.connect(lambda:TRIR_widgets_defining.import_reloaded(instance))

        instance.TRIRplottingbutton =instance.findChild(QtWidgets.QPushButton,'TRIRrefreshbutton')
        instance.TRIRplottingbutton.clicked.connect(lambda:TRIR_widgets_defining.TRIR_plot(instance))

        instance.TRIRscanonebutton =instance.findChild(QtWidgets.QPushButton,'subscanone')
        instance.TRIRscanonebutton.clicked.connect(lambda:TRIR_widgets_defining.subtractfirstscan(instance))

        instance.TRIRgeneratebackground =instance.findChild(QtWidgets.QPushButton,'genbackground')
        instance.TRIRgeneratebackground.clicked.connect(lambda:TRIR_widgets_defining.generate_background_fit(instance))

        instance.exportcombo =instance.findChild(QtWidgets.QComboBox,'exportcombo')
        instance.TRIRexportdata =instance.findChild(QtWidgets.QPushButton,'exportbutton')
        instance.TRIRexportdata.clicked.connect(lambda:TRIR_widgets_defining.exportdatacomp(instance))

        instance.TRIRexportdata_npy =instance.findChild(QtWidgets.QPushButton,'exportbutton_2')
        instance.TRIRexportdata_npy.clicked.connect(lambda:TRIR_widgets_defining.exportdata_npyfile(instance))

        instance.TRIR_delta_checkbox= instance.findChild(QtWidgets.QCheckBox,'deltacheckbox')
        instance.TRIR_delta_value = instance.findChild(QtWidgets.QLineEdit,'limitnumber_2')
        instance.TRIRcombobox_contour = instance.findChild(QtWidgets.QComboBox, 'TRIRcombobox_2')
        instance.TRIR_limit_checkbox = instance.findChild(QtWidgets.QCheckBox, 'limitcheckbox')
        #defining shortcuts for fast work
        instance.TRIR_cut_checkbox = instance.findChild(QtWidgets.QCheckBox, 'showcutcheckbox')
        instance.TRIR_cut_value = instance.findChild(QtWidgets.QLineEdit, 'cutnumber')

        instance.TRIRlistbox = instance.findChild(QtWidgets.QListWidget,'delaylistbox')
        instance.TRIRlistbox.setSelectionMode(QtWidgets.QListWidget.SelectionMode.ExtendedSelection)
        """  shortcut = QtGui.QKeySequence(QtCore.Key_M)
        instance.shortcut = QtGui.QShortcut(shortcut, instance)
        instance.shortcut.activated.connect(lambda:TRIR_widgets_defining.TRIRimportfunc(instance)) """
        instance.TRIRexportcut = instance.findChild(QtWidgets.QPushButton, 'exportcut')
        instance.TRIRexportcut.clicked.connect(lambda: TRIR_widgets_defining.exportcut_dpt(instance))


















    '''####################################################################################
    This part from now will be all about defining functions for the different buttons above
    ####################################################################################'''

    def clearcanva(instance):
        #print('cleared frame')
        instance.data_ax.cla()
        instance.bg_ax.cla()
        instance.rms_bg_ax.cla()
        instance.diff_ax.cla()
        instance.noise_ax.cla()
        instance.noiseall_ax.cla()

        #instance.data_ax.set_xlabel('time [ps]',labelpad=.1)
        instance.data_ax.set_title('raw',pad=.1)
        #instance.bg_ax = instance.fig.add_subplot(instance.grid[0:3, 4:7],sharey=instance.data_ax,sharex=instance.data_ax)
        instance.bg_ax.set_title('background',pad=.1)
        #instance.rms_bg_ax = instance.fig.add_subplot(instance.grid[0:3, 8:11])
        instance.rms_bg_ax.set_title('std deviation',pad=.1)
        instance.rms_bg_ax.set_xlabel('scans',labelpad=.1)
        instance.rms_bg_ax.set_ylabel('pixels',labelpad=.1)
        #instance.noise_ax = instance.fig.add_subplot(instance.grid[4:7, 0:3])
        #instance.noise_ax.set_title('noise',pad=.1)
        instance.noise_ax.set_xlabel('scans',labelpad=.1)
        instance.noise_ax.set_ylabel('pixels',labelpad=.1)
        #instance.noiseall_ax = instance.fig.add_subplot(instance.grid[8:11, 0:3])
        instance.noiseall_ax.set_title('trace of all scans',pad=.1)
        instance.noiseall_ax.set_xlabel('scans',labelpad=.1)
        instance.noiseall_ax.set_ylabel('Pixels',labelpad=.1)
        #instance.diff_ax = instance.fig.add_subplot(instance.grid[4:11, 4:11],sharey=instance.data_ax,sharex=instance.data_ax)
        instance.diff_ax.set_title('Diff Signal',pad=.1)
        instance.diff_ax.set_xlabel('time',labelpad=.1)
        instance.diff_ax.set_ylabel('wn',labelpad=.1)

        try:
            instance.cbmain.remove()
            #instance.cbnoise.remove()
            #instance.cb_raw.remove()
        except:
            print('SOMETHING WRONG')

        instance.canvas.draw()

    def TRIR_plot(instance):
        TRIR_widgets_defining.clearcanva(instance)
        '''This function is called when the plotting button in IRIS is pressed 
        There are a few things that are happing in the last seconds before plotting:
        '''
        print('plotting')
        plt.figure(0,figsize=(10, 10))
        instance.levelnumber = instance.findChild(QtWidgets.QLineEdit,'levelsnumber')
        instance.limitnumber = instance.findChild(QtWidgets.QLineEdit,'limitnumber')
        delta_od_bool = instance.TRIR_delta_checkbox.isChecked()
        try:
            levelnum = int(instance.levelnumber.text())
        except ValueError as e:
            print("levelnumber has to be an integer", e)

        TRIR_widgets_defining.clearcanva(instance)

        maxval,minval= pyTRIR_pack.colormapsfor_TRIR.findmaxval(jsondataset['data'],0.8)
        raw_map= instance.data_ax.contourf(jsondataset['delays'],jsondataset['wn'],jsondataset['data'],
                                           levels=levelnum,cmap='RdBu_r',vmin=minval,vmax=maxval, alpha=1)#,vmin=cmin,vmax=cmax)
        instance.cb_raw = instance.fig.colorbar(raw_map, cax=instance.data_ax_CBAR,ticks=[minval,0,maxval])

        maxval,minval= pyTRIR_pack.colormapsfor_TRIR.findmaxval(jsondataset['bgdata'],0.8)
        instance.bg_ax.contourf(jsondataset['delays'],jsondataset['wn'],jsondataset['bgdata'],levels=levelnum,cmap='RdBu_r',vmin=minval,vmax=maxval,alpha=1)
        #bg_map = instance.bg_ax.pcolormesh(np.arange(len(jsondataset['delays'])), np.arange(len(jsondataset['wn'])),(jsondataset['bgdata']), cmap='RdBu_r',shading='auto')  # vmin=minval,vmax=maxval)
        #instance.cb_bg = instance.fig.colorbar(bg_map, cax=instance.bg_ax_CBAR, ticks=[minval, 0, maxval])
        print('THE RANGE',np.arange(len(jsondataset['wn'])))
        #rmsdata = pyTRIR.modify_arrays.subtract_bg_rms(jsondataset)
        maxval,minval= pyTRIR_pack.colormapsfor_TRIR.findmaxval(jsondataset['std_deviation'],instance.limitnumber.text())
        clipped_stddev = np.clip(jsondataset['std_deviation'],a_min=minval,a_max = maxval)
        rmscolors=instance.rms_bg_ax.pcolormesh(jsondataset['delays'],np.arange(len(jsondataset['wn'])),clipped_stddev,cmap='magma')
        instance.cbstdplot = instance.fig.colorbar(rmscolors, cax=instance.stdmeanperdelay_ax_CBAR)
        
        #The main plot in the middle to gcheck results
        global mainplot
        databgsub = pyTRIR_pack.modify_arrays.subtract_bg(jsondataset)
        maxval,minval= pyTRIR_pack.colormapsfor_TRIR.findmaxval(databgsub,instance.limitnumber.text())
        if instance.TRIR_limit_checkbox.isChecked():
            maxval = float(instance.limitnumber.text())
            minval = -float(instance.limitnumber.text())

        levels_main = levelnum
        if delta_od_bool:
            delta = instance.TRIR_delta_value.text()
            levels_main = int((maxval-minval)//float(delta))
            print('LEVELS = ',levels_main)
        clipped_databgsub = np.clip(databgsub,a_min=minval,a_max = maxval)
        norm = colors.Normalize(vmin=minval, vmax=maxval)
        custom_rwb_colormap = pyTRIR_pack.colormapsfor_TRIR.create_custom_colormap('#0056AC', '#AC0000')
        sm = plt.cm.ScalarMappable(norm=norm, cmap=custom_rwb_colormap)
        mainplot=instance.diff_ax.contourf(jsondataset['delays'],jsondataset['wn'],clipped_databgsub,levels=levels_main,cmap=custom_rwb_colormap,vmin=minval,vmax=maxval,alpha=1)#'RdBu_r''seismic'
        print('Max '+str(maxval) + ' & min '+str(minval))
        levels = mainplot.levels
        print('levels:', levels)

        axins1 = inset_axes(instance.diff_ax,width="30%",  # width: 30% of parent_bbox width
                                    height="5%",  # height: 5%
                                    loc="upper right",borderpad=1)
        
        instance.cbmain = instance.fig.colorbar(sm, cax=axins1, orientation="horizontal", ticks=[minval,0,maxval],format='%.0e')
        instance.cbmain.set_label(label='OD',weight='bold')

        if delta_od_bool:
            label = str('∆OD=' + str(f"{float(instance.TRIR_delta_value.text()):.2g}"))
            instance.cbmain.set_label(label=label, weight='bold')

        if instance.TRIRcombobox_contour.currentText() == 'contour + lines':
            diff_map2 = instance.diff_ax.contour(jsondataset['delays'], jsondataset['wn'], jsondataset['data'],
                                            levels=levels,linewidths=.3,colors='k',vmin=minval,vmax=maxval)

        #instance.axinsetnoisecolorbar = inset_axes(instance.noise_ax,width="30%", height="5%" ,loc=1)



        print(str(instance.TRIR_cut_value.text()))

        try:
            if instance.TRIR_cut_checkbox.isChecked():
                print('Show Cuts CHECK:', str(instance.TRIR_cut_checkbox.isChecked()))
                selected_indexes = [index.row() for index in instance.TRIRlistbox.selectedIndexes()]
                selected_delays = [index.text() for index in instance.TRIRlistbox.selectedItems()]
                print("Selected DELAYS:", selected_delays,"Selected Indexes:", selected_indexes)
                for i in selected_indexes:
                    instance.noise_ax.plot(jsondataset['wn'], databgsub[:, i], linewidth=.9)

                instance.noise_ax.legend(selected_delays,prop={'size': 7})
                instance.noise_ax.set_xlim(float(jsondataset['wn'][0]), float(jsondataset['wn'][-1]))
                instance.noise_ax.yaxis.set_major_formatter(ScalarFormatter(useMathText=True))
                instance.noise_ax.yaxis.get_major_formatter().set_powerlimits((0, 3))
                if str(instance.TRIR_cut_value.text())=='auto':
                    instance.noise_ax.set_ylim(bottom=None, top=None, emit=False, auto=False, ymin=None, ymax=None)
                else:
                    try:
                        limit = float(str((instance.TRIR_cut_value.text())))
                        instance.noise_ax.set_ylim(ymin=-limit, ymax=limit)
                    except:
                        print('not accepted string limit for scan cut', 'proceed to autoscale')
                        instance.noise_ax.set_ylim(bottom=None, top=None, emit=False, auto=False, ymin=None, ymax=None)

            else:
                noisedelayindex = instance.TRIRlistbox.currentRow()
                mapnoise = instance.noise_ax.pcolormesh(np.arange(np.shape(jsondataset['noise'])[1]),
                                                        np.arange(np.shape(jsondataset['noise'])[2]),
                                                        np.transpose(jsondataset['noise'][noisedelayindex]),
                                                        cmap='viridis')
                instance.cbnoise = instance.fig.colorbar(mapnoise, cax=instance.noise_ax_CBAR)
            
        except:
            print('ERROR SCANPLOT: Select delay to display scans, automatically setting delay item to index 0')
            instance.TRIRlistbox.setCurrentRow(0)
            instance.noise_ax.pcolormesh(np.arange(np.shape(jsondataset['noise'])[1]),np.arange(np.shape(jsondataset['noise'])[2]),np.transpose(jsondataset['noise'][0]),cmap='viridis')

        noisealldata= pyTRIR_pack.modify_arrays.noiseallscans(jsondataset)
        maxval,minval= pyTRIR_pack.colormapsfor_TRIR.findmaxval(jsondataset['noise'],instance.limitnumber.text())
        instance.noiseall_ax.pcolormesh(np.arange(np.shape(noisealldata)[0]),np.arange(np.shape(noisealldata)[1]),noisealldata.transpose(),cmap='viridis')

        instance.logcheck = instance.findChild(QtWidgets.QCheckBox,'logscalecheckbox')
        logstate= instance.logcheck.isChecked()
        if logstate:
            xaxislow,xaxishigh = pyTRIR_pack.modify_arrays.getlogaxis(jsondataset)
            instance.data_ax.set_xlim(xaxislow,xaxishigh)
            instance.data_ax.set_xscale('log')
            instance.rms_bg_ax.set_xscale('log')
            instance.rms_bg_ax.set_xlim(xaxislow,xaxishigh)

        if instance.TRIRcombobox.currentText() == 'weighted':
            instance.noise_ax.set_title('wheights',pad=.1)
        
        if instance.TRIRcombobox.currentText() == 's2s_signal':
            instance.noise_ax.set_title('s2s_signal',pad=.1)

        if instance.TRIR_cut_checkbox.isChecked():
                instance.noise_ax.set_title('delay cuts', pad=.1)

        instance.canvas.draw()
        #print('plotted')

        #plt.close()













    def TRIRimportfunc(instance):
        global jsondataset
        '''Function called when import button is pressed triggers a lot of other functions to load data'''
        print('asking values from GUI as INPUT')
        instance.TRIRpixelnumber = instance.findChild(QtWidgets.QLineEdit,'TRIRpixelnum')
        detectorsize = instance.TRIRpixelnumber.text()
        instance.TRIRscanstring = instance.findChild(QtWidgets.QLineEdit,'scannumberedit')
        scanstring = instance.TRIRscanstring.text()
        instance.TRIRdelaystring = instance.findChild(QtWidgets.QLineEdit,'delaynumberedit')
        delaystring = instance.TRIRdelaystring.text()
        instance.TRIRcombobox = instance.findChild(QtWidgets.QComboBox,'TRIRcombobox')
        importoptstring = instance.TRIRcombobox.currentText()
        print('IMPORT METHOD=', importoptstring,'WITH (detectorsize,scans,delays)=',str(tuple((detectorsize,scanstring,delaystring))))
        instance.file_dialog = QtWidgets.QFileDialog()
        instance.file_dialog.setFileMode(QtWidgets.QFileDialog.FileMode.ExistingFile)  # Set the mode to select an existing file
        instance.file_dialog.setNameFilter("All files (*.*)")  # Set filters for file all types
        if instance.file_dialog.exec() == QtWidgets.QFileDialog.DialogCode.Accepted:
            file_path = instance.file_dialog.selectedFiles()
        #else:
            #break

        print('selected path=',file_path)

        if importoptstring == 's2s_signal':
                    #try function am ende addieren
                    jsondataset = pyTRIR_pack.TRIR.importinitfunction(file_path,scanstring,delaystring,detectorsize,mode='s2s_signal')
        if importoptstring == 'weighted':
                    print('still under construction')
                    jsondataset = pyTRIR_pack.TRIR.importinitfunction(file_path,scanstring,delaystring,detectorsize,mode='weights')
        if importoptstring == 'averaged':
                    print('averaged')
                    jsondataset = pyTRIR_pack.TRIR.importinitfunction(file_path, scanstring, delaystring, detectorsize,mode='averaged')

        instance.TRIRwnlowlabel = instance.findChild(QtWidgets.QLabel,'TRIRwnlownumber')
        instance.TRIRwnlowlabel.setText(str(round(float(jsondataset['wn'][0]),2)))
        instance.TRIRwnhighlabel = instance.findChild(QtWidgets.QLabel,'wnhighnumber')
        instance.TRIRwnhighlabel.setText(str(round(float(jsondataset['wn'][-1]),2)))


        instance.TRIRlistbox.clear()
        for delaytime in jsondataset['delays']:
                    instance.TRIRlistbox.addItem(f'{delaytime: .3g}')
        instance.TRIRlistbox.setCurrentRow(0)


        instance.TRIRscannumber = instance.findChild(QtWidgets.QLabel,'scannumber_2')
        instance.TRIRscannumber.setText(str(jsondataset['scannumber']))
        instance.TRIRdelaynumber = instance.findChild(QtWidgets.QLabel,'delaynumber')
        instance.TRIRdelaynumber.setText(str(jsondataset['delaynumber']))
        instance.TRIRdelaystring.setText(str(jsondataset['delayslice']))




        '''After import button activate few other buttons to unlock more actions
        '''
        instance.actionbutton_viewer = instance.findChild(QtGui.QAction,'actionTRIR_viewer')
        instance.actionbutton_viewer.setEnabled(not instance.actionbutton_viewer.isEnabled())

        instance.TRIRplottingbutton.setEnabled(True)
        instance.TRIRscanonebutton.setEnabled(True)
        instance.TRIRreloadbutton.setEnabled(True)
        instance.TRIRgeneratebackground.setEnabled(True)
        instance.TRIRexportdata.setEnabled(True)
        instance.TRIRexportdata_npy.setEnabled(True)
        instance.TRIRexportcut.setEnabled(True)







        #toolframe_widget_commands.refresh(jsondataset)

    def import_reloaded(instance):
        '''Function to reimport the last chosenfile again to fastly get data by other scanslices or to cut of delays
        This is needed since the datasets are weighted during import. therefore changing settings for data analysis 
        needs to reload the complete set
        '''
        global jsondataset
        instance.TRIRpixelnumber = instance.findChild(QtWidgets.QLineEdit,'TRIRpixelnum')
        detectorsize = instance.TRIRpixelnumber.text()
        instance.TRIRscanstring = instance.findChild(QtWidgets.QLineEdit,'scannumberedit')
        scanstring = instance.TRIRscanstring.text()
        instance.TRIRdelaystring = instance.findChild(QtWidgets.QLineEdit,'delaynumberedit')
        delaystring = instance.TRIRdelaystring.text()
        importoptstring = instance.TRIRcombobox.currentText()
        print('IMPORT METHOD=', importoptstring,'WITH (detectorsize,scans,delays)=',str(tuple((detectorsize,scanstring,delaystring))))

        jsondataset = pyTRIR_pack.TRIR.reload(scanstring,delaystring,detectorsize,importoptstring)

                
        instance.TRIRwnlowlabel = instance.findChild(QtWidgets.QLabel,'TRIRwnlownumber')
        instance.TRIRwnlowlabel.setText(str(round(float(jsondataset['wn'][0]),2)))
        instance.TRIRwnhighlabel = instance.findChild(QtWidgets.QLabel,'wnhighnumber')
        instance.TRIRwnhighlabel.setText(str(round(float(jsondataset['wn'][-1]),2)))

        #instance.TRIRlistbox = instance.findChild(QtWidgets.QListWidget,'delaylistbox')
        instance.TRIRlistbox.clear()
        for delaytime in jsondataset['delays']:
                    instance.TRIRlistbox.addItem(f'{delaytime: .3g}')
        instance.TRIRlistbox.setCurrentRow(0)


        instance.TRIRscannumber = instance.findChild(QtWidgets.QLabel,'scannumber_2')
        instance.TRIRscannumber.setText(str(jsondataset['scannumber']))
        instance.TRIRdelaynumber = instance.findChild(QtWidgets.QLabel,'delaynumber')
        instance.TRIRdelaynumber.setText(str(jsondataset['delaynumber']))
        instance.TRIRdelaystring.setText(str(jsondataset['delayslice']))









    def subtractfirstscan(instance):
        global jsondataset
        print('subtracting scan 1')
        newweighteddat = pyTRIR_pack.modify_arrays.sub_delay1(jsondataset['data'])
        jsondataset['data']= newweighteddat


    def generate_background_fit(instance):
        global jsondataset
        instance.TRIRpolyorder = instance.findChild(QtWidgets.QLineEdit,'polyorderedit')
        polyorder = int(instance.TRIRpolyorder.text())
        instance.TRIRpixelslice = instance.findChild(QtWidgets.QLineEdit,'pixelfitedit')
        pixelslice = str(instance.TRIRpixelslice.text())
        instance.TRIRfitdelay = instance.findChild(QtWidgets.QLineEdit,'fitdelaysedit')
        fitdelayslice = str(instance.TRIRfitdelay.text())
        print('BACKGROUND CORRECTION','Polynomial-order=',polyorder,'Pixelslice=',pixelslice,'Fitting to delays=',fitdelayslice)
        bgarraydata,xdata,ydata,polyfitx,polyfity,bgparameterarray = pyTRIR_bgcorr.TRIRbgcorr(jsondataset,polyorder,fitdelayslice,pixelslice)
        jsondataset['bgdata'] = bgarraydata


        class newwindow(QtWidgets.QMainWindow):
            def __init__(self,parent=None):
                super().__init__(parent)
                uic.loadUi('pyqtwindowfiles/bggenerating_window.ui', self)
                #Frame for the canvas
                self.BGCORRcanvasframe = self.findChild(QtWidgets.QFrame,'canvasframesc')
                self.BGCORRcanvasframe.setMinimumSize(400, 1000)
                #Canvas
                self.BGCORRhorizontalLayout= QtWidgets.QVBoxLayout(self.BGCORRcanvasframe)
                self.BGCORRhorizontalLayout.setObjectName('canvas scroll layout')
                #the canvas
                self.BGCORRfig = plt.figure(figsize=(10,15))
                plt.rc('font', size=10) #controls default text size
                plt.rcParams['xtick.major.pad']='1'
                plt.rcParams['ytick.major.pad']='1'


                delaynumber = 8
                grid = self.BGCORRfig.add_gridspec(int(delaynumber/2+3), 2, hspace=0, wspace=0,bottom=0.09,top=0.95,left=0.1,right=0.9)
                for i in range(int(delaynumber/2)):
                    delayplot = self.BGCORRfig.add_subplot(grid[i, 0])
                    delaydist = len(jsondataset['delays'])//delaynumber
                    indexx = delaydist * i
                    print(indexx)
                    delayplot.plot(xdata,jsondataset['data'][:,indexx],label= str(round(jsondataset['delays'][indexx],2)),linewidth=.6)
                    delayplot.legend()
                    delayplot.plot(xdata,bgarraydata[:,indexx],color= 'y',linewidth=.6)
                    delayplot.scatter(pyTRIR_bgcorr.cut1d(pixelslice,xdata),pyTRIR_bgcorr.cut1d(pixelslice,bgarraydata[:,indexx]),marker='.',s=1,color='r')
                    #delayplot.yaxis.set_ticklabels([])

                    delayplot2 = self.BGCORRfig.add_subplot(grid[i, 1],sharey=delayplot)
                    indexx2 = int(delaydist * i + delaynumber/2*delaydist)
                    print(indexx2)
                    delayplot2.plot(xdata,jsondataset['data'][:,indexx2],label= str(round(jsondataset['delays'][indexx2],2)),linewidth=.6)
                    delayplot2.legend()
                    delayplot2.plot(xdata,bgarraydata[:,indexx2],color= 'y',linewidth=.6)
                    delayplot2.scatter(pyTRIR_bgcorr.cut1d(pixelslice,xdata),pyTRIR_bgcorr.cut1d(pixelslice,bgarraydata[:,indexx2]),s=1,marker='.',color='r')
                    #delayplot2.yaxis.set_ticklabels([])

                latestdelay = self.BGCORRfig.add_subplot(grid[int(delaynumber/2+1)-1:int(delaynumber/2+2), :])
                latestdelay.plot(xdata,jsondataset['data'][:,-1],linewidth=.7,label= str(round(jsondataset['delays'][-1],2)))
                latestdelay.scatter(pyTRIR_bgcorr.cut1d(pixelslice,xdata),pyTRIR_bgcorr.cut1d(pixelslice,bgarraydata[:,-1]),s=1)
                latestdelay.legend()
                latestdelay.plot(polyfitx,polyfity,linewidth=.7)
                latestdelay.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

                par1 = self.BGCORRfig.add_subplot(grid[int(delaynumber/2+2),0])
                par2 = self.BGCORRfig.add_subplot(grid[int(delaynumber/2+2),1])
                par1.plot(jsondataset['delays'],bgparameterarray[0],label='offset',linewidth=.7)
                par1.errorbar(jsondataset['delays'],bgparameterarray[0],yerr=bgparameterarray[1],capsize=0.5,linewidth=.7,fmt=' ')
                par2.plot(jsondataset['delays'],bgparameterarray[2],label='y factor',linewidth=.7)
                par2.errorbar(jsondataset['delays'],bgparameterarray[2],yerr=bgparameterarray[3],capsize=0.5,linewidth=.7,fmt=' ')
                par1.set_xscale('log')
                par2.set_xscale('log')
                par1.ticklabel_format(axis='y',style='sci')
                par2.ticklabel_format(axis='y',style='sci')
                par1.legend()
                par2.legend()
                print('yfactor:',list(bgparameterarray[2]))
                print('yfactor_error:',list(bgparameterarray[3]))

                self.BGCORRcanvas = FigureCanvasQTAgg(self.BGCORRfig) 
                #add canvas to widget
                self.BGCORRhorizontalLayout.addWidget(self.BGCORRcanvas)
                self.BGCORRcanvas.draw()


        topwindow = newwindow(instance)
        topwindow.show()




    def exportdatacomp(instance):
        plotname = str(instance.exportcombo.currentText())
        file_name, _ = QtWidgets.QFileDialog.getSaveFileName()
        pyTRIR_pack.TRIR.exportdata(file_name,jsondataset,plotname)

    def exportdata_npyfile(instance):
        plotname = str(instance.exportcombo.currentText())
        file_name, _ = QtWidgets.QFileDialog.getSaveFileName()
        pyTRIR_pack.TRIR.exportdata_to_npyfile(file_name,jsondataset,plotname)

    def exportcut_dpt(instance):
        selected_items = instance.TRIRlistbox.selectedIndexes()
        delay_index_list = [int(item.row()) for item in selected_items]
        file_name, _ = QtWidgets.QFileDialog.getSaveFileName()
        pyTRIR_pack.TRIR.exportcut(file_name,jsondataset,delay_index_list)

    
