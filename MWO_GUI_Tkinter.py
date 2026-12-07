#!/usr/bin/env python3
"""
Application:  MWO - Mech Info (Tkinter GUI version)
Author:  BSFEMA
Note:  I would appreciate it if you kept my attribution as the original author in any fork or remix that is made.
Purpose:  For MWO - Mechwarrior Online Legends, login (https://mwomercs.com/) and provide basic statistics on how many mechs you have, which mechs you are missing, list duplicate mechs, and list which mechs have started to be skilled, but not fully skilled.
Requires:  requests
"""

import tkinter as tk
from tkinter import ttk
import sys
import time
import requests
import time
import datetime
import threading


MWO_Email = ""   # Enter your https://mwomercs.com/ email address here if you don't want to have to keep entering it manually.
MWO_Password = ""   # Enter your https://mwomercs.com/ password here if you don't want to have to keep entering it manually.


def start_processing():
    MWO_Email = username_entry.get()
    MWO_Password = password_entry.get()
    process_btn.config(text="Processing", bg="#F44336", fg="black", disabledforeground="black", state=tk.DISABLED, font=("Courier New", 10, "bold"))
    root.update_idletasks()
    text_box.delete("1.0", tk.END)
    root.update_idletasks()
    start = datetime.datetime.now()
    text_box.insert(tk.END, str("========================================================") + "\n")
    text_box.insert(tk.END, str("Starting!  =  " + str(start)) + "\n")
    text_box.insert(tk.END, str("========================================================") + "\n")
    #################################################################
    header_info = {'User-Agent': 'python-requests/2.31.0', 'Accept': '*/*', 'Connection': 'keep-alive', 'Referer': "https://mwomercs.com/login?return=%2Fprofile"}
    with requests.Session() as session:
        status.set("Loggin in...")
        progress_bar['value'] = 0
        root.update_idletasks()
        session.headers.update(header_info)
        # Get _token
        r = session.get('https://mwomercs.com/login', headers=header_info)
        token = str(r.content)
        token =token.split("<input type=\"hidden\" name=\"_token\" value=\"")
        token = token[1]
        token = token.split("\"")
        token = token[0]
        payload = {'_token': token, 'return': "/profile", 'email': MWO_Email, 'password': MWO_Password}
        r = session.post("https://mwomercs.com/login", data=payload)
        if r.status_code == 200:
            # GET ACCOUNT INFO
            status.set("Get Account Info...")
            root.update_idletasks()
            r = session.get('https://mwomercs.com/mech-collection/data', headers=header_info)
            mechs = r.json()
            # Walk through the mechs and make the "display_name" uppercasem, because "HLF-a(P)" exists.  (Thanks PGI)
            status.set("Processing Mechs...")
            root.update_idletasks()
            for mech in mechs['collection']:
                for chassis in mech['variants']:
                    mech['variants'][chassis]['display_name'] = mech['variants'][chassis]['display_name'].upper()
            # Fix known data inconistancies  (Thanks PGI)
            mechs['collection'][6]['variants']['3803']['name'] = mechs['collection'][6]['variants']['3803']['display_name']  # change 'fle-16-c' to 'FLE-W-C'
            ###
            All_Mechs = {}
            owned_mechs = {}
            variant_classes = {}
            # Build list of variants to weight classes for easier lookup later
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    variant_classes[mech['variants'][variant]['display_name']] = mech['class']
                    # Also include non special versions
                    variant_classes[mech['variants'][variant]['display_name'].split("(")[0]] = mech['class']
            text_box.insert(tk.END, str("All Individual Mech Variants:" + "\n"))
            text_box.insert(tk.END, str("Total = " + str(mechs['totals']['total'])) + "\n")
            text_box.insert(tk.END, str("Owned = " + str(mechs['totals']['owned'])) + "\n")
            text_box.insert(tk.END, str("Not Owned = " + str(int(mechs['totals']['total']) - int(mechs['totals']['owned']))) + "\n")
            text_box.insert(tk.END, str("Percent Owned = " + str(round(int(mechs['totals']['owned']) / int(mechs['totals']['total']) * 100, 2)) + "%") + "\n")
            root.update_idletasks()
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    temp_name = mech['variants'][variant]['display_name']
                    if temp_name in owned_mechs:
                        owned_mechs[temp_name][0] = owned_mechs[temp_name][0] + 1
                    else:
                        if mech['variants'][variant]['owned'] == True:
                            owned_mechs[temp_name] = [1, mech['variants'][variant]['mech_ids']]
            text_box.insert(tk.END, str("========================================================") + "\n")
            text_box.insert(tk.END, str("Non-Special Mech Variants (P),(C),(I),(S),(G),(L),(LGD),(O),(TSP),(R),(CS),(H),etc.:") + "\n")
            root.update_idletasks()
            for mech in mechs['collection']:
                for variant in mech['variants']:
                    if "(" in mech['variants'][variant]['display_name']:
                        temp_name = mech['variants'][variant]['display_name'].split("(")[0]
                    else:
                        temp_name = mech['variants'][variant]['display_name']
                    if temp_name in All_Mechs:
                        All_Mechs[temp_name] = All_Mechs[temp_name]
                    else:
                        All_Mechs[temp_name] = 0
                    if mech['variants'][variant]['owned'] == True:
                        All_Mechs[temp_name] = All_Mechs[temp_name] + 1
            Total_Count = 0
            Total_Owned = 0
            for item in All_Mechs:
                Total_Count = Total_Count + 1
                if All_Mechs[item] > 0:
                    Total_Owned = Total_Owned + 1
            text_box.insert(tk.END, str("Total = " + str(Total_Count)) + "\n")
            text_box.insert(tk.END, str("Owned = " + str(Total_Owned)) + "\n")
            text_box.insert(tk.END, str("Not Owned = " + str(int(Total_Count) - int(Total_Owned))) + "\n")
            text_box.insert(tk.END, str("Percent Owned = " + str(round(int(Total_Owned) / int(Total_Count) * 100, 2)) + "%") + "\n")
            text_box.insert(tk.END, str("========================================================") + "\n")
            root.update_idletasks()
            # Duplicate_Mechs
            Duplicate_Mechs = {}
            Duplicate_Mech_Count = 0
            text_box.insert(tk.END, str("Duplicate Mechs:") + "\n")
            for item in owned_mechs:
                if len(owned_mechs[item][1]) > 1:
                    Duplicate_Mechs[item] = owned_mechs[item][1]
                    Duplicate_Mech_Count += 1
            for item in Duplicate_Mechs:
                text_box.insert(tk.END, str("   " + variant_classes[item] + ": " + str(item) + " = " + str(len(Duplicate_Mechs[item]))) + "\n")
            text_box.insert(tk.END, str("========================================================") + "\n")
            root.update_idletasks()
            # Missing variants
            text_box.insert(tk.END, str("Missing Mech Variants:") + "\n")
            for item in All_Mechs:
                if All_Mechs[item] == 0:
                    text_box.insert(tk.END, str("   " + variant_classes[item] + ": " + str(item)) + "\n")
            text_box.insert(tk.END, str("========================================================") + "\n")
            root.update_idletasks()
            # Skill Points
            status.set("Processing Mech Skills")
            text_box.insert(tk.END, str("Mechs with Skill Points 1-90:") + "\n")
            root.update_idletasks()
            Fully_Skilled = []
            Partially_Skilled = []
            Not_Skilled = []
            total_skilled = 0
            progress_count = 0
            for item in owned_mechs:
                for element in owned_mechs[item][1]:
                    progress_count += 1
                    # This 1 second pause is needed otherwise it would http error out for too many calls
                    # There isn't anything in the http headers that specifies a rate limit, but the 1 second pause seems to work
                    time.sleep(1)
                    r = session.get('https://mwomercs.com/mech-collection/data/stats?mid[0]=' + str(element) + '&', headers=header_info)
                    temp = r.json()
                    if int(temp['mechs'][0]['skills']['NumEquippedSkillNodes']) == 91:
                        Fully_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled = total_skilled + 1
                    elif int(temp['mechs'][0]['skills']['NumEquippedSkillNodes']) > 0:
                        # Partially_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        Partially_Skilled.append([item, temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled = total_skilled + 1
                    else:
                        Not_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        # Partially_Skilled.append([item, temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
                        total_skilled = total_skilled + 1
                    # Progress bar (to give an estimate of how ling this will take), but only works in debug mode?
                    status.set("Processing Skills:  %.2f%%  " % (progress_count / (Duplicate_Mech_Count + mechs['totals']['owned']) * 100) + str(item))
                    progress_bar['value'] = (progress_count / (Duplicate_Mech_Count + mechs['totals']['owned']) * 100)
                    root.update_idletasks()
            ###########################
            text_box.insert(tk.END, str("Total Mechs:  " + str(total_skilled)) + "\n")
            text_box.insert(tk.END, str("Fully Skilled Mechs:  " + str(len(Fully_Skilled)) + " = " + str(round((len(Fully_Skilled) / total_skilled) * 100, 2)) + "%") + "\n")
            text_box.insert(tk.END, str("Partially Skilled Mechs:  " + str(len(Partially_Skilled)) + " = " + str(round((len(Partially_Skilled) / total_skilled) * 100, 2)) + "%") + "\n")
            for partial in Partially_Skilled:
                text_box.insert(tk.END, str("   " + variant_classes[partial[0]] + ": " + str(partial[0]) + " - " + str(partial[1])) + "\n")
            text_box.insert(tk.END, str("Not Skilled Mechs:  " + str(len(Not_Skilled)) + " = " + str(round((len(Not_Skilled) / total_skilled) * 100, 2)) + "%") + "\n")
            root.update_idletasks()
    #################################################################
    finish = datetime.datetime.now()
    difference = finish - start
    text_box.insert(tk.END, str("========================================================") + "\n")
    text_box.insert(tk.END, str("Done!  =  " + str(finish) + "  =  " + str(round(difference.total_seconds(), 2)) + " seconds or " + str(round(difference.total_seconds() / 60, 2)) + " minutes") + "\n")
    text_box.insert(tk.END, str("========================================================") + "\n")
    root.update_idletasks()
    status.set("Ready")
    process_btn.config(text="Process", bg="#4CAF50", fg="white", state=tk.NORMAL, font=("Courier New", 10, "bold"))
    root.update_idletasks()


def start_thread():
    # Execute the task in a separate background thread
    task_thread = threading.Thread(target=start_processing)
    task_thread.start()


def select_all(event):
    event.widget.tag_add("sel", "1.0", "end")
    event.widget.mark_set("insert", "end")  # Optional: moves cursor to the end
    return "break"  # Prevents default Ctrl+A behavior


root = tk.Tk()
# Create the main window
root.title("MWO - Mech Info")
root.geometry("800x600")
# Configure grid row/column weights so elements scale properly
root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(2, weight=1)  # Give the text widget row the flexing space
# --- ROW 1: Username and Password Fields ---
top_frame = tk.Frame(root)
top_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
tk.Label(top_frame, text="Username:").pack(side=tk.LEFT, padx=5)
username_entry = tk.Entry(top_frame, width=30)
username_entry.pack(side=tk.LEFT, padx=5)
tk.Label(top_frame, text="Password:").pack(side=tk.LEFT, padx=5)
password_entry = tk.Entry(top_frame, width=30, show="*")  # Hides password text
password_entry.pack(side=tk.LEFT, padx=5)
if len(MWO_Email) > 0:
    username_entry.insert(0, MWO_Email)
if len(MWO_Password) > 0:
    password_entry.insert(0, MWO_Password)
if MWO_Email == "" or MWO_Password == "":
    if len(sys.argv) == 3:
        if "@" in str(sys.argv[1]):
            MWO_Email = str(sys.argv[1])
            MWO_Password = str(sys.argv[2])
            username_entry.insert(0, MWO_Email)
            password_entry.insert(0, MWO_Password)
# --- ROW 2: Processing Button ---
process_btn = tk.Button(root, text="Process", command=start_thread, bg="#4CAF50", fg="white", font=("Courier New", 10, "bold"))
process_btn.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
# --- ROW 3: Bidirectional Scrollable Textbox ---
text_frame = tk.Frame(root)
text_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=5)
# Wrap set to 'none' ensures lines don't break early, forcing the horizontal scroll to trigger
text_box = tk.Text(text_frame, wrap="none", width=80)
# Add CTRL+A (select all) hotkey
text_box.bind("<Control-a>", select_all)
text_box.bind("<Control-A>", select_all)
# Scrollbars
v_scroll = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_box.yview)
h_scroll = tk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=text_box.xview)
# Link scrollbars to the text box widget
text_box.config(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
# Grid layout inside the text frame container
text_box.grid(row=0, column=0, sticky="nsew")
v_scroll.grid(row=0, column=1, sticky="ns")
h_scroll.grid(row=1, column=0, sticky="ew")
text_frame.grid_rowconfigure(0, weight=1)
text_frame.grid_columnconfigure(0, weight=1)
# --- ROW 4: Progress Bar ---
bottom_frame = tk.Frame(root)
bottom_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=10)
status = tk.StringVar()
status.set("Ready")
status_label = tk.Label(bottom_frame, textvariable=status, font=("Arial", 9, "italic"))
status_label.pack(anchor="w")
progress_bar = ttk.Progressbar(bottom_frame, orient=tk.HORIZONTAL, mode='determinate')
progress_bar.pack(fill=tk.X, pady=2)
# Start the application loop
root.mainloop()
