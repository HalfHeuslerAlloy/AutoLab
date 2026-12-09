# -*- coding: utf-8 -*-
"""
Created on Thu Jun 11 09:32:04 2026

@author: csk42
Module to create a tk Treeview for dynamic setup of sweeps/ramps
Create a frame in which this lives to add in buttons/sliders ect
without impacting the overall design
"""

import tkinter as tk
from tkinter import ttk
#Stolen from https://coderslegacy.com/how-to-make-ttk-treeview-editable-python/
checkbox="\u2610"
checkedbox="\u2612"
class EntryPopup(ttk.Entry):#Class to create a tk.Entry variable bound to an event(in this case, double-click)
    def __init__(self, parent, iid, column, text, **kw):
        super().__init__(parent.RampFrame, **kw)
        self.tv = parent.Tree  # reference to parent window's treeview
        self.iid = iid  # row id
        self.column = column 

        self.insert(0, text) 
        self['exportselection'] = False  # Prevents selected text from being copied to  
                                         # clipboard when widget loses focus
        self.focus_force()  # Set focus to the Entry widget
        self.select_all()   # Highlight all text within the entry widget
        self.bind("<Return>", self.on_return) # Enter key bind
        self.bind("<Control-a>", self.select_all) # CTRL + A key bind
        self.bind("<Escape>", lambda *ignore: self.destroy()) # ESC key bind
        
    def on_return(self, event):
        '''Insert text into treeview, and delete the entry popup'''
        rowid = self.tv.focus()  # Find row id of the cell which was clicked
        vals = self.tv.item(rowid, 'values')  # Returns a tuple of all values from the row with id, "rowid"
        vals = list(vals)  # Convert the values to a list so it becomes mutable
        vals[self.column] = self.get()  # Update values with the new text from the entry widget
        self.tv.item(rowid, values=vals)  # Update the Treeview cell with updated row values
        self.destroy()  # Destroy the Entry Widget

        
    def select_all(self, *ignore):
        ''' Set selection on the whole text '''
        self.selection_range(0, 'end')
        return 'break' # returns 'break' to interrupt default key-bindings

class Dynamic_Ramps(tk.Frame):
    
    def __init__(self, master, columns={"Target":["Float",0],"Rate":["Float",0.5],"Switch":["Bool",False]}):
        super().__init__(master)
        self.RampFrame=tk.Frame(master)
        
        
        self.Tree = ttk.Treeview(self.RampFrame, columns=list(columns.keys()), show='headings')
        self.Tree.tag_configure("grey", foreground='#cccccc')
        self.Tree.tag_configure("orange", background='#eddd63')
        self.Row_Number=1
        self.default_values_list=[]
        for key in columns.keys():
            self.Tree.heading(str(key),text=str(key))
            self.Tree.column(key,width=83)
            
            if columns[key][0] != "Bool" or type(columns[key][1]) != bool:
                self.default_values_list.append(columns[key][1])
            else:
                #in the case of Bools, we want the displayed text to be either a checkbox or a checked box,
                #based on the unicode characters. 
                if columns[key][1] == False:
                    self.default_values_list.append(checkbox)
                else:
                    self.default_values_list.append(checkedbox)
                    
            #get the default values and populate the 1st row with the default values
        self.Tree.bind("<Double-1>",lambda event: self.onDoubleClick(event))
        self.Tree.insert("","end",values=self.default_values_list)
        self.Tree.grid(row=0,column=0, rowspan=5)
        
# =============================================================================
#         BUTTON GUI SECTIONS
# =============================================================================
        self.AppendButton = tk.Button(self.RampFrame,text="Append",command=self.insert_Row)
        self.AppendButton.grid(row=0, column=1,padx=5, pady=5)
        
        self.DeleteButton = tk.Button(self.RampFrame,text="Delete",command=self.delete_Row)
        self.DeleteButton.grid(row=1, column=1,padx=5, pady=5)
        
    def insert_Row(self):
        """
        Uses the default values to generate a new row in the table
        """
        self.Row_Number+=1
        if self.Row_Number%2 == 0:
            self.Tree.insert("","end",values=self.default_values_list, tag="orange")
        else:
            self.Tree.insert("","end",values=self.default_values_list)
        
    def delete_Row(self):
        """
        Deletes the last row from the table

        """
        self.Tree.delete(self.Tree.get_children()[-1])
        self.Row_Number-=1
    
# =============================================================================
#     SET PARAMETER SECTION
# =============================================================================
        
    def onDoubleClick(self, event):
        try:
            self.entryPopup.destroy()
        except AttributeError:
            pass
        
        #get row/column
        rowid=self.Tree.identify_row(event.y)
        column=self.Tree.identify_column(event.x)
        
        if not rowid:#if header is clicked, RowId will return blank
            return
        
        x,y,width,height=self.Tree.bbox(rowid,column)
        #y-axis offset
        pady=height//2
        
        text=self.Tree.item(rowid,'values')[int(column[1:])-1]
        if text not in ([checkbox, checkedbox]):
            self.entryPopup = EntryPopup(self, rowid, int(column[1:])-1, text)
            self.entryPopup.place(x=x, y=y+pady, width=width, height=height, anchor='w')
        elif text == checkbox:#if you've d-clicked on a checkbox, toggle, rather than attempt to enter the UCode character
            vals=list(self.Tree.item(rowid,'values'))#use the same trick as the entryPopup to set the value
            vals[int(column[1:])-1]=checkedbox
            self.Tree.item(rowid,values=vals)
        else:
            vals=list(self.Tree.item(rowid,'values'))
            vals[int(column[1:])-1]=checkbox
            self.Tree.item(rowid,values=vals)
            
# =============================================================================
#         OUTPUT VALUE SECTIONS
# =============================================================================
        
    def get_Column(self,column_name):
        """
        Return the values in the given TreeView

        Parameters
        ----------
        column_name : Str
            Name of the Column in question

        Returns
        -------
        A list of the values within the column

        """
        column_values = []
        for id in self.Tree.get_children():
            column_values.append(self.Tree.item(id, "values")[self.Tree["columns"].index(column_name)])
        return column_values
        
    def get_Row(self,row_index):
        """
        Return the values of a given row index

        Parameters
        ----------
        row_index : Int
            Index of the row in question

        Returns
        -------
        The values of the row

        """
        #print("get_children return value: ", self.Tree.get_children())
        values=list(self.Tree.item(self.Tree.get_children()[row_index], "values"))
        for x  in range (0,len(values)):#go through and sanitise the checkbox back into Bools
            if values[x] == checkedbox:
                values[x] = True
            elif values[x] == checkbox:
                values[x] = False
            else:
                pass
        return (tuple(values))
        
    def output_Table(self):
        """
        Dump all the values from the table
        
        Returns
        -------
        A list of length N where N is the number of Rows.

        """
        output=[]
        for row in self.Tree.get_children():
            values=list(self.Tree.item(row, "values"))
            for x  in range (0,len(values)):#go through and sanitise the checkbox back into Bools
                if values[x] == checkedbox:
                    values[x] = True
                elif values[x] == checkbox:
                    values[x] = False
                else:
                    pass
            output.append(tuple(values))
    
        if len(output) != 0:
            return output
        else:
            return None
        
    def unBind(self):
        """
        Un-bind all methods and grey-out the table.
        Realistically this shouldnt matter, the contents of the table SHOULD only be read when the start-button is clicked.

        Returns
        -------
        None.

        """
        
        self.AppendButton["state"]="disabled"
        self.DeleteButton["state"]="disabled"
        self.Tree.unbind("<Double-1>")
        #self.Tree.configure(foreground="#cccccc")
        
    def reBind(self):
        """
        Reverse of unBind. Reactivated buttons, enable editing of table. 

        """
        self.AppendButton["state"]="active"
        self.DeleteButton["state"]="active"
        self.Tree.bind("<Double-1>",lambda event: self.onDoubleClick(event))
    