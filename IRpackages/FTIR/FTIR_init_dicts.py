'''
Module to initalize Datastructures to handle Backend of the FTIR GUI via dicts or json
This is to safe GUI settings changed by the user and create datasets with individual setting for imported spectras

his code was separated to have a better overview of the data sets of the modules and to make easier adjustments
later if the set has to be extended with additional entries in later software versions
'''
import numpy as np
from typing import Iterable

from numpy.matlib import empty


def init():
    '''
    Initialization dict to set values in the GUI Textedits
    Gets called once when the FTIR module is started
    '''
    init_dict = {
        'xlabel': r'wavenumbers $cm^{-1}$',
        'ylabel': r'$\Delta$ abs. [mOD]',
        'xhigh': 4000,
        'xlow' : 1000,
        'yhigh': 1500 ,
        'ylow' : -500,
        'ymulti':1000
        }

    return init_dict




def initialprojectdict():
    """Function backend dict when FTIR module is started

            Args:
                None
            Returns:
                dataset (dict) :               dict with all arguments combined to keys

            Description:                                                                                -
                generates dict with one entry called 'nofiles'. Will be shown as dataset in widget and should be deleted
                manually handled as an empty dataset
    """
    emptydataset = j_son_spectrum(x=list(),y=list(),bg=False,bgkey='',bgscale=1,show=False,col='black',lwidth=1,lstyle='dashed',lab='nofile',subpl=0)
    projectdict = {'no files':emptydataset}
    return projectdict





def j_son_spectrum(x: Iterable[float],y: Iterable[float],bg: bool,bgkey: str,bgscale: float,show: bool,col: str,lwidth: float,lstyle: str,lab: str,subpl: int):
    """Function generates dict for each imported dataset

            Args:
                x      (list/ array-like):     x values of dataset
                y      (list/ array-like):     y values of dataset
                bg     (bool):                 boolean to decide if background is to be subtracted
                bgkey  (str):                  string of background dataset key to subtract
                bgscale(float):                float factor to scale background spectrum
                show   (bool):                 bool if True dataset will be plotted when hitting the plotbutton
                col    (str):                python colorstring (example: 'red','blue'...)
                lwidth (float):                float with line width
                lstyle (str):                  python linestyle string (example: 'dotted','dashed'...)
                lab    (str):                  label of dataset, dont need to be the same as key but can
                subpl  (int):                  integer 0 or 1 to select upper or lower potting area

            Returns:
                dataset (dict)                 dict with all arguments combined to keys

            Description:                                                                                -
                Function to handle datasets in the backend of the Gui. For me it was the easiest and most understandable way to
                create a backend for the FTIR Module.

                Each imported dataset will be added to a backend dict via a key which will be initially the filename. To that key
                a dataset dict will be created to save all changes made in the gui for the specific dataset

                By pressing the plot button the script will run through every entry in the backend dict check for each dataset if
                to be plotted etc.
    """
    dataset = {'xdata': x,
                    'ydata': y,
                    'bg': bg,
                    'bgkey':bgkey,
                    'bgscale': bgscale,
                    'show': show,       #defaults
                    'color': col,    #...
                    'linewidth': lwidth,
                    'linestyle':lstyle,
                    'label':lab ,
                    'subplot': subpl         
                            }
    print('dataset created')
    return dataset