#!/usr/bin/env python3
"""
Application:  MWO - Mech Info
Author:  BSFEMA
Note:  I would appreciate it if you kept my attribution as the original author in any fork or remix that is made.
Purpose:  For MWO - Mechwarrior Online Legends, login (https://mwomercs.com/) and provide basic statistics on how many mechs you have, which mechs you are missing, list duplicate mechs, and list which mechs have started to be skilled, but not fully skilled.
Requires:  PyGObject (gi), requests
"""

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Pango
import threading
import sys
import requests
import time
import datetime

MWO_Email = ""   # Enter your https://mwomercs.com/ email address here if you don't want to have to keep entering it manually.
MWO_Password = ""   # Enter your https://mwomercs.com/ password here if you don't want to have to keep entering it manually.

# ---------------------------------------------------------------------------
# Main application window
# ---------------------------------------------------------------------------

class MechLoginApp(Gtk.Window):

	def __init__(self):
		super().__init__(title="MWO - Mech Info")
		self.set_border_width(14)
		self.set_default_size(800, 600)
		self.set_resizable(True)
		root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
		self.add(root)
		# ── Credentials row ────────────────────────────────────────────────
		cred_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
		root.pack_start(cred_row, False, False, 0)
		# User Name
		user_label = Gtk.Label(label="User Name:")
		user_label.set_halign(Gtk.Align.END)
		cred_row.pack_start(user_label, False, False, 0)
		self.username_entry = Gtk.Entry()
		self.username_entry.set_placeholder_text("Enter username…")
		self.username_entry.set_hexpand(True)
		cred_row.pack_start(self.username_entry, True, True, 0)
		# (Spacer)
		spacer = Gtk.Label(label="")
		spacer.set_size_request(12, -1)
		cred_row.pack_start(spacer, False, False, 0)
		# Password
		pass_label = Gtk.Label(label="Password:")
		pass_label.set_halign(Gtk.Align.END)
		cred_row.pack_start(pass_label, False, False, 0)
		self.password_entry = Gtk.Entry()
		self.password_entry.set_visibility(False)   # mask characters
		self.password_entry.set_placeholder_text("Enter password…")
		self.password_entry.set_hexpand(True)
		# Pressing Enter in the password field is equivalent to clicking Login
		self.password_entry.connect("activate", self.on_login_clicked)
		cred_row.pack_start(self.password_entry, True, True, 0)
		# ── Login button ───────────────────────────────────────────────────
		self.login_button = Gtk.Button(label="Login and Process Mechs")
		self.login_button.connect("clicked", self.on_login_clicked)
		# Make the button visually prominent
		style_ctx = self.login_button.get_style_context()
		style_ctx.add_class("suggested-action")
		root.pack_start(self.login_button, False, False, 0)
		# ── Scrollable output text view ────────────────────────────────────
		scroll = Gtk.ScrolledWindow()
		scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
		scroll.set_min_content_height(260)
		root.pack_start(scroll, True, True, 0)
		self.output_view = Gtk.TextView()
		self.output_view.set_editable(False)
		self.output_view.set_cursor_visible(False)
		self.output_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
		self.output_view.set_left_margin(6)
		self.output_view.set_right_margin(6)
		self.output_view.set_top_margin(4)
		self.output_view.set_bottom_margin(4)
		# Use a monospace font to keep column-aligned output neat
		# self.output_view.modify_font(Pango.FontDescription("Monospace 10"))   # This is the old/depreciated way
		css_provider = Gtk.CssProvider()
		css_data = "textview { font-family: 'Courier New'; font-size: 10pt; }"   # You can change the output font here
		css_provider.load_from_data(css_data.encode("utf-8"))
		style_context = self.output_view.get_style_context()
		style_context.add_provider(css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
		self.output_buf = self.output_view.get_buffer()
		scroll.add(self.output_view)
		self._scroll_win = scroll  # kept for auto-scroll
		# ── Progress bar ───────────────────────────────────────────────────
		self.progress = Gtk.ProgressBar()
		self.progress.set_show_text(True)
		self.progress.set_text("Ready")
		root.pack_start(self.progress, False, False, 0)
		# ── Check if MWO Email and Password are entered and update the GUI ───────────────────────────────────────────────────
		if len(MWO_Email) > 0:
			self.username_entry.set_text(MWO_Email)
		if len(MWO_Password) > 0:
			self.password_entry.set_text(MWO_Password)
		# ── Start GUI ───────────────────────────────────────────────────
		self.show_all()

	# ── Thread-safe helpers ─────────────────────────────────────────────────

	def _append_output(self, text: str) -> bool:
		"""Append a line to the output view and scroll to the bottom."""
		end = self.output_buf.get_end_iter()
		self.output_buf.insert(end, text + "\n")
		# Auto-scroll to the last line
		adj = self._scroll_win.get_vadjustment()
		adj.set_value(adj.get_upper())
		return False  # GLib.idle_add callback must return False to run once

	def _set_progress(self, fraction: float, label: str = "") -> bool:
		self.progress.set_fraction(max(0.0, min(1.0, fraction)))
		if label:
			self.progress.set_text(label)
		return False

	def _set_button_sensitive(self, sensitive: bool) -> bool:
		self.login_button.set_sensitive(sensitive)
		return False

	# Convenience wrappers that schedule from any thread
	def log(self, text: str):
		GLib.idle_add(self._append_output, text)

	def set_progress(self, fraction: float, label: str = ""):
		GLib.idle_add(self._set_progress, fraction, label)

	# ── Button handler ──────────────────────────────────────────────────────

	def on_login_clicked(self, _widget):
		username = self.username_entry.get_text().strip()
		password = self.password_entry.get_text().strip()
		if not username:
			self._append_output("⚠  Please enter a username.")
			return
		if not password:
			self._append_output("⚠  Please enter a password.")
			return
		# Clear previous output and disable button while running
		self.output_buf.set_text("")
		self.login_button.set_sensitive(False)
		self._set_progress(0.0, "Starting…")
		worker = threading.Thread(
			target=self._login_and_process_mechs,
			args=(username, password),
			daemon=True,
		)
		worker.start()

	# ── Background worker ───────────────────────────────────────────────────

	def _login_and_process_mechs(self, username: str, password: str):
		start = datetime.datetime.now()
		self.log("========================================================")
		self.log("Starting!  =  " + str(start))
		self.log("========================================================")
		try:
			self.set_progress(0.0, "Logging in…")
			scraper = requests.Session()
			header_info = {'User-Agent': 'python-requests/2.31.0', 'Accept': '*/*', 'Connection': 'keep-alive', 'Referer': "https://mwomercs.com/"}
			payload = {
				'email': username,
				'password': password,
				'return': "/profile"
			}
			# ── Step 1: Authenticate
			with requests.Session() as session:
				session.headers.update(header_info)
				response = session.post("https://mwomercs.com/do/login", data=payload)
				# print(response.text)
				if response.status_code == 200:
					# ── Step 2: Get Account Info
					self.set_progress(0.0, "Get Account Info…")
					r = session.get('https://mwomercs.com/mech-collection/data', headers=header_info)
					mechs = r.json()
					self.set_progress(0.0, "Processing Mechs…")
					# ── Step 3: Walk through the mechs and make the "display_name" uppercasem, because "HLF-a(P)" exists...
					for mech in mechs['collection']:
						for chassis in mech['variants']:
							mech['variants'][chassis]['display_name'] = mech['variants'][chassis]['display_name'].upper()
					# ── Step 3a: Mech housekeeping
					All_Mechs = {}
					owned_mechs = {}
					variant_classes = {}
					# Build list of variants to weight classes for easier lookup later
					for mech in mechs['collection']:
						for variant in mech['variants']:
							variant_classes[mech['variants'][variant]['display_name']] = mech['class']
					# ── Step 4: Print Account Totals (all variants)
					end = self.output_buf.get_end_iter()
					self.log("All Individual Mech Variants:")
					self.log("Total = " + str(mechs['totals']['total']))
					self.log("Owned = " + str(mechs['totals']['owned']))
					self.log("Not Owned = " + str(int(mechs['totals']['total']) - int(mechs['totals']['owned'])))
					self.log("Percent Owned = " + str(round(int(mechs['totals']['owned']) / int(mechs['totals']['total']) * 100, 2)) + "%")
					# ── Step 5: Create list of "owned" mechs
					for mech in mechs['collection']:
						for variant in mech['variants']:
							temp_name = mech['variants'][variant]['display_name']
							if temp_name in owned_mechs:
								owned_mechs[temp_name][0] = owned_mechs[temp_name][0] + 1
							else:
								if mech['variants'][variant]['owned'] == True:
									owned_mechs[temp_name] = [1, mech['variants'][variant]['mech_ids']]
					self.log("========================================================")
					# ── Step 6: Get and Print list of non-special mech variants
					self.log("Non-Special Mech Variants (P),(C),(I),(S),(G),(L),(LGD),(O),(TSP),(R),(CS),etc.:")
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
					self.log("Total = " + str(Total_Count))
					self.log("Owned = " + str(Total_Owned))
					self.log("Not Owned = " + str(int(Total_Count) - int(Total_Owned)))
					self.log("Percent Owned = " + str(round(int(Total_Owned) / int(Total_Count) * 100, 2)) + "%")
					self.log("========================================================")
					###########################
					# ── Step 7:  Get and Print list of duplicate mechs
					Duplicate_Mechs = {}
					Duplicate_Mech_Count = 0
					self.log("Duplicate Mechs:")
					for item in owned_mechs:
						if len(owned_mechs[item][1]) > 1:
							Duplicate_Mechs[item] = owned_mechs[item][1]
							Duplicate_Mech_Count += 1
					for item in Duplicate_Mechs:
						self.log("   " + variant_classes[item] + ": " + str(item) + " = " + str(len(Duplicate_Mechs[item])))
					self.log("========================================================")
					# Missing variants
					# Also, for whatever reason the "Hellspawn" (Heavy) shows up in the middle of the Medium mechs.
					# This is from the json account data that MWO sends back.
					# I may re-order the dictionary information at some later point, but not at teh moment...
					self.log("Missing Mech Variants:")
					for item in All_Mechs:
						if All_Mechs[item] == 0:
							self.log("   " + variant_classes[item] + ": " + str(item))
					self.log("========================================================")
					self.progress.set_text("Processing Mech Skills")
					# ── Step 8:  Get skill points for all owned mechs
					self.log("Mechs with Skill Points 1-90:")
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
								Partially_Skilled.append([item, temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
								total_skilled = total_skilled + 1
							else:
								Not_Skilled.append([temp['mechs'][0]['name'], temp['mechs'][0]['skills']['NumEquippedSkillNodes'], element])
								total_skilled = total_skilled + 1
							self.set_progress(progress_count / (Duplicate_Mech_Count + mechs['totals']['owned']), f"Processing Skills:  %.2f%%  " % (progress_count / (Duplicate_Mech_Count + mechs['totals']['owned']) * 100) + str(item))
					###########################
					# ── Step 9:  Print list of mechs (and skill level) with skills != 0 or 91
					self.log("Total Mechs:  " + str(total_skilled))
					self.log("Fully Skilled Mechs:  " + str(len(Fully_Skilled)) + " = " + str(round((len(Fully_Skilled) / total_skilled) * 100, 2)) + "%")
					self.log("Partially Skilled Mechs:  " + str(len(Partially_Skilled)) + " = " + str(round((len(Partially_Skilled) / total_skilled) * 100, 2)) + "%")
					for partial in Partially_Skilled:
						self.log("   " + variant_classes[partial[0]] + ": " + str(partial[0]) + " - " + str(partial[1]))
					self.log("Not Skilled Mechs:  " + str(len(Not_Skilled)) + " = " + str(round((len(Not_Skilled) / total_skilled) * 100, 2)) + "%")
					self.set_progress(1.0, f"Done!")
		except requests.exceptions.ConnectionError:
			self.log("\n✗  Network error: could not reach the server.")
			self.log("   Check your internet connection and try again.")
			self.set_progress(0.0, "Connection error")
		except requests.exceptions.Timeout:
			self.log("\n✗  Request timed out.  The server took too long to respond.")
			self.set_progress(0.0, "Timeout")
		except requests.exceptions.HTTPError as exc:
			self.log(f"\n✗  HTTP error: {exc}")
			self.set_progress(0.0, "HTTP error")
		except Exception as exc:
			self.log(f"\n✗  Unexpected error: {exc}")
			self.set_progress(0.0, "Error")
		finally:
			GLib.idle_add(self._set_button_sensitive, True)
		finish = datetime.datetime.now()
		difference = finish - start
		self.log("========================================================")
		self.log("Done!  =  " + str(finish) + "  =  " + str(round(difference.total_seconds(), 2)) + " seconds or " + str(round(difference.total_seconds() / 60, 2)) + " minutes")
		self.log("========================================================")

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
	app = MechLoginApp()
	app.connect("destroy", Gtk.main_quit)
	Gtk.main()

if __name__ == "__main__":
	# You can pass commandline parameters for your https://mwomercs.com/ email address and password (it does require both to work)
	if MWO_Email == "" or MWO_Password == "":
		if len(sys.argv) == 3:
			if "@" in str(sys.argv[1]):
				MWO_Email = str(sys.argv[1])
				MWO_Password = str(sys.argv[2])
	main()